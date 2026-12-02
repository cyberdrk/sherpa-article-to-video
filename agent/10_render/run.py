"""Stage 10, render. Owner: code. HyperFrames turns an HTML composition into MP4; the same input always gives the
same file. Every word on screen comes from the script, so it is exact. Fallback: an FFmpeg text render."""
from __future__ import annotations
import html, json, shutil, subprocess
from pathlib import Path

from ..core import ROOT, StageFailed, load_yaml

START = "Building the video: one HTML scene per line, rendered with HyperFrames."
HF = "hyperframes@0.10.10"
GAP = 0.35


def esc(t):
    return html.escape(t or "")


def hi(text, word):
    t = esc(text)
    for w in [x.strip() for x in (word or "").split(",") if x.strip()][:2]:
        if esc(w) in t:
            t = t.replace(esc(w), f'<span class="k">{esc(w)}</span>', 1)
    return t.replace("\n", "<br>")


def scene_html(f, i, start, dur, assets, step_no=None):
    st, os_ = f["scene_type"], hi(f.get("on_screen"), f.get("highlight"))
    img = assets.get("image")
    bg = f'<img class="bg" src="{img}">' if img else '<div class="bg grad"></div>'
    if st == "step_card":
        body = f'<div class="center"><div class="lbl">Step {step_no}</div><h1>{os_}</h1></div>'
        bg = '<div class="bg grad"></div>'
    elif st == "excerpt_card":
        body = f'<div class="quote"><p>{os_}</p></div>'
    elif st == "sherpa_screen" and assets.get("screen"):
        bg = '<div class="bg grad"></div>'
        body = f'<div class="screen"><img src="{assets["screen"]}"></div><div class="lower">{os_}</div>'
    elif st == "end_card":
        bg = '<div class="bg grad"></div>'
        body = f'<div class="center"><h1>{os_}</h1><div class="brand">Sherpa Academy · Pocket FM</div></div>'
    elif img:
        body = f'<div class="lower">{os_}</div>'
    else:
        body = f'<div class="center"><h2>{os_}</h2></div>'
    return (f'<div class="clip scene" id="s{i}" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="0">'
            f'{bg}<div class="shade"></div>{body}</div>')


CSS = """
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:var(--ground)}
.clip{position:absolute;inset:0;overflow:hidden}
.bg{position:absolute;inset:-2%;width:104%;height:104%;object-fit:cover}
.grad{background:radial-gradient(120% 90% at 30% 20%,var(--purple) 0%,var(--blue) 45%,var(--ground) 100%)}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,11,16,.15) 0%,rgba(14,11,16,.55) 100%)}
.center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 160px}
h1{font:700 104px/1.08 var(--display);color:var(--ink);margin:0;letter-spacing:-.02em}
h2{font:650 84px/1.12 var(--display);color:var(--ink);margin:0;letter-spacing:-.015em}
.k{color:var(--gold)}
.lbl{font:600 34px var(--display);color:var(--gold);text-transform:uppercase;letter-spacing:.14em;margin-bottom:28px}
.lower{position:absolute;left:120px;right:120px;bottom:110px;font:650 64px/1.15 var(--display);color:var(--ink);text-shadow:0 4px 30px rgba(0,0,0,.6)}
.quote{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:0 220px}
.quote p{font:italic 500 66px/1.3 var(--excerpt);color:var(--ink);text-align:center;margin:0;text-shadow:0 4px 30px rgba(0,0,0,.7)}
.screen{position:absolute;left:50%;top:46%;width:1300px;transform:translate(-50%,-50%);border-radius:22px;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,.6);border:2px solid rgba(255,255,255,.12)}
.screen img{display:block;width:100%}
.brand{margin-top:40px;font:500 34px var(--display);color:var(--muted);letter-spacing:.06em}
"""


def build(ctx, sb, voice, music):
    d = ctx.stage_dir("10_render") / "project"
    if d.exists():
        shutil.rmtree(d)
    (d / "assets").mkdir(parents=True)
    shutil.copy(ROOT / "vendor" / "gsap.min.js", d / "gsap.min.js")
    style = load_yaml("style_bible.yaml")["palette"]
    lines = {l["scene"]: l for l in voice["lines"]}
    clips, audio, tl, t = [], [], [], 0.0
    steps = 0
    for i, f in enumerate(sb["frames"], 1):
        if f["scene_type"] == "step_card":
            steps += 1
        line = lines.get(f["scene"], {"seconds": f["duration_s"], "file": None})
        dur = round(line["seconds"] + GAP + (0.6 if f["scene_type"] in ("step_card", "end_card") else 0), 2)
        assets = {}
        for k in ("image", "screen"):
            if f.get(k):
                src = Path(f[k]) if Path(f[k]).is_absolute() else ctx.run_dir / f[k]
                if src.exists():
                    dst = d / "assets" / f"{k}_{i}{src.suffix}"
                    shutil.copy(src, dst); assets[k] = f"assets/{dst.name}"
        clips.append(scene_html(f, i, t, dur, assets, steps))
        if line.get("file"):
            a = d / "assets" / f"vo_{i}.wav"; shutil.copy(ctx.run_dir / line["file"], a)
            audio.append(f'<audio src="assets/vo_{i}.wav" data-start="{t + 0.15:.2f}" data-duration="{line["seconds"]:.2f}" data-volume="1"></audio>')
        tl.append(f'tl.from("#s{i} .center,#s{i} .lower,#s{i} .quote,#s{i} .screen",{{opacity:0,y:24,duration:0.45,ease:"power2.out"}},{t + 0.05:.2f});')
        if assets.get("image") or assets.get("screen"):
            tl.append(f'tl.fromTo("#s{i} .bg,#s{i} .screen img",{{scale:1}},{{scale:1.08,duration:{dur:.2f},ease:"none"}},{t:.2f});')
        f["render_start_s"], f["render_duration_s"] = round(t, 2), dur
        t += dur
    if music:
        shutil.copy(music, d / "assets" / "music.wav")
        audio.append(f'<audio src="assets/music.wav" data-start="0" data-duration="{t:.2f}" data-volume="0.16"></audio>')
    root = ":root{" + f"--ground:{style['ground']};--ink:{style['ink']};--muted:{style['ink_muted']};--gold:{style['accent_gold']};" \
           f"--purple:{style['accent_purple']};--blue:{style['accent_blue']};--display:Inter,'Helvetica Neue',Arial,sans-serif;--excerpt:Georgia,serif" + "}"
    page = (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=1920, height=1080">'
            f'<script src="gsap.min.js"></script><style>{root}{CSS}</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{t:.2f}" data-width="1920" data-height="1080">'
            + "".join(clips) + "".join(audio) +
            '</div><script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});'
            + "".join(tl) + 'window.__timelines["main"]=tl;</script></body></html>')
    (d / "index.html").write_text(page, encoding="utf-8")
    (d / "package.json").write_text("{}")
    return d, round(t, 2)


def music_bed(seconds: float, out: Path) -> Path:
    """Lean fallback score: a quiet synthesised pad (premium uses Eleven Music)."""
    chord = "+".join(f"0.05*sin(2*PI*{f}*t)" for f in (110, 164.8, 220, 329.6))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"aevalsrc='{chord}':s=48000:d={seconds:.1f}", "-af", "lowpass=f=900,afade=t=in:d=2,afade=t=out:st="
                    f"{max(0, seconds - 3):.1f}:d=3", str(out)], check=True)
    return out


def run(ctx):
    sb = ctx.read_json("08_storyboard", "storyboard.json")
    voice = ctx.read_json("09_voice", "voice.json")
    est = voice["total_s"] + 3
    music = None
    if ctx.tools.get("music", "none") == "none":
        music = music_bed(est, ctx.stage_dir("10_render") / "music.wav")
        ctx.log.emit("10_render", "decision", "Music: a quiet synthesised bed (the premium stack composes a score with Eleven Music).")
    else:
        music = music_bed(est, ctx.stage_dir("10_render") / "music.wav")
        ctx.log.emit("10_render", "fallback", "Eleven Music is not wired in this build; using the synthesised bed.")
    proj, total = build(ctx, sb, voice, music)
    ctx.write_json("08_storyboard", "storyboard.json", sb)
    out = ctx.stage_dir("10_render") / "video_raw.mp4"
    r = subprocess.run(["npx", "-y", HF, "render", "-o", str(out), "--quiet"], cwd=proj, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0 or not out.exists():
        ctx.log.emit("10_render", "fallback", "HyperFrames could not render; using the FFmpeg text render.", {"stderr": r.stderr[-800:]})
        ffmpeg_fallback(ctx, sb, voice, out)
    ctx.log.emit("10_render", "artifact", f"Rendered {total:.0f} s of video with {'HyperFrames' if r.returncode == 0 else 'FFmpeg'}.",
                 {"seconds": total})


def ffmpeg_fallback(ctx, sb, voice, out: Path):
    parts = []
    d = ctx.stage_dir("10_render")
    lines = {l["scene"]: l for l in voice["lines"]}
    for i, f in enumerate(sb["frames"], 1):
        line = lines[f["scene"]]
        txt = (f.get("on_screen") or "").replace(":", r"\:").replace("'", "")
        seg = d / f"seg_{i:02d}.mp4"
        a = ["-i", str(ctx.run_dir / line["file"])] if line.get("file") else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x0E0B10:s=1920x1080:d={line['seconds'] + GAP:.2f}",
                        *a, "-vf", f"drawtext=text='{txt}':fontcolor=0xF4EEE6:fontsize=72:x=(w-text_w)/2:y=(h-text_h)/2",
                        "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(seg)], check=True)
        parts.append(seg)
    lst = d / "concat.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
