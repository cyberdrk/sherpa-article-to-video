"""Stage 10, render. Owner: code. HyperFrames turns an HTML composition into MP4; the same input always gives the
same file. Every word on screen comes from the script, so it is exact. Fallback: an FFmpeg text render."""
from __future__ import annotations
import html, json, re, shutil, subprocess
from pathlib import Path

from ..core import ROOT, StageFailed, load_yaml

LOGO = ROOT / "data" / "brand" / "sherpa_logo.png"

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


SPLIT = re.compile(r"\s*(?:\n|·|→|\|)\s*")
NUM = re.compile(r"\b\d{1,3}(?:,\d{3})+\b|\b\d+(?:\.\d+)?\b")


def parts(text):
    """Split on-screen text into items, keeping every word as written."""
    return [p for p in SPLIT.split(text or "") if p.strip()]


LIST_COMMA = re.compile(r",\s+(?![^()]*\))")        # a list comma has a space after it; "50,000" never splits


STEP_LABEL = re.compile(r"^(step|chapter|part)\s*\d+$", re.I)


def items(text):
    ps = [p for p in parts(text) if not STEP_LABEL.match(p.strip())]     # the card already says "Step N"
    if len(ps) == 1 and _plain_list(ps[0]):      # "a, b, c" lists become separate items
        ps = [x.strip() for x in LIST_COMMA.split(ps[0]) if x.strip()]
    return ps[:7]


def _plain_list(t):
    """A list, not a sentence: two or more list commas and no sentence break inside."""
    return len(LIST_COMMA.findall(t)) >= 2 and not re.search(r"[.?!:;]\s", t.strip())


def is_list(text):
    ps = [p for p in parts(text) if not STEP_LABEL.match(p.strip())]
    return len(ps) == 1 and _plain_list(ps[0])


def orbs():
    return ('<div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>'
            '<svg class="wave" viewBox="0 0 1920 200" preserveAspectRatio="none"><path d="M0,100 C240,40 480,160 720,100 '
            'S1200,40 1440,100 S1800,160 1920,100" /></svg>')


def scene_html(f, i, start, dur, assets, step_no=None, chapter="", logo=None, total_steps=0, prev=None):
    prev = prev or {}
    st, os_ = f["scene_type"], hi(f.get("on_screen"), f.get("highlight"))
    img = assets.get("image")
    bg = f'<img class="bg" src="{img}">' if img else f'<div class="bg grad"></div>{orbs()}'
    plain = '<div class="bg grad"></div>' + orbs()
    if st == "step_card":
        bg = plain
        ps = items(f.get("on_screen"))
        if is_list(f.get("on_screen")):          # a plain list: every item is a chip, none promoted to a heading
            head, rest, big = "", ps, " big"
        else:
            head, rest, big = (hi(ps[0], f.get("highlight")) if ps else os_), ps[1:], ""
        chips = "".join(f'<span class="chip{big}">{hi(x, f.get("highlight"))}</span>' for x in rest)
        dots = "".join(f'<i class="{"on" if n + 1 <= (step_no or 0) else ""}"></i>' for n in range(max(total_steps, step_no or 0)))
        body = (f'<div class="step"><div class="num">{step_no}</div><div class="stxt"><div class="lbl">Step {step_no}</div>'
                f'{f"<h1>{head}</h1>" if head else ""}<div class="chips">{chips}</div><div class="dots">{dots}</div></div></div>')
    elif st == "excerpt_card":
        ps = parts(f.get("on_screen"))
        tag = f'<div class="tag">{esc(ps[0])}</div>' if len(ps) > 1 else ""
        quote = hi(" ".join(ps[1:]) if len(ps) > 1 else (f.get("on_screen") or ""), f.get("highlight"))
        body = f'<div class="quote"><div class="qm">&ldquo;</div>{tag}<p>{quote}</p></div>'
    elif st == "sherpa_screen" and assets.get("screen"):
        bg = plain
        body = (f'<div class="screen"><div class="bar"><i></i><i></i><i></i><span>sherpa.pocketfm.com</span></div>'
                f'<img src="{assets["screen"]}"></div><div class="lower">{os_}</div>')
    elif st == "diagram" and not img and (len(items(f.get("on_screen"))) >= 2 and re.search(r"·|→|\|", f.get("on_screen") or "")
                                          or len(items(prev.get("on_screen"))) >= 2):
        bg = plain
        own = items(f.get("on_screen")) if re.search(r"·|→|\|", f.get("on_screen") or "") else []   # a line break alone is not a list
        its, title = (own, "") if len(own) >= 2 else (items(prev.get("on_screen")), os_)   # the parts just named, drawn as a map
        nodes = '<div class="arrow">&rarr;</div>'.join(f'<div class="node"><b>{n + 1}</b>{hi(x, f.get("highlight"))}</div>'
                                                       for n, x in enumerate(its))
        body = (f'<div class="dtitle">{title}</div>' if title else "") + f'<div class="flow">{nodes}</div>'
    elif st == "before_after" and len(parts(f.get("on_screen"))) >= 2 and not img:
        bg = plain
        a, b = parts(f.get("on_screen"))[:2]
        body = (f'<div class="split"><div class="half l"><p>{hi(a, f.get("highlight"))}</p></div>'
                f'<div class="half r"><p>{hi(b, f.get("highlight"))}</p></div><div class="vs"></div></div>')
    elif st == "chart" and not img and len(set(re.findall(r"\b\d{1,3}(?:,\d{3})+\b", (prev.get("vo") or "") + " " + (f.get("vo") or "")))) >= 2:
        bg = plain
        said = (prev.get("vo") or "") + " " + (f.get("vo") or "")
        # milestones the narrator says, as said: thousands only, never a step size ("every 20,000") or a small count
        nums = [m.group(0) for m in re.finditer(r"\b\d{1,3}(?:,\d{3})+\b", said)
                if not said[max(0, m.start() - 6):m.start()].lower().endswith("every ")]
        nums = list(dict.fromkeys(nums))[:6]
        vals = [float(n.replace(",", "")) for n in nums]
        lo, hi_ = min(vals), max(vals)
        ticks = "".join(f'<div class="tick" style="left:{8 + 84 * ((v - lo) / ((hi_ - lo) or 1)):.1f}%"><span>{esc(n)}</span></div>'
                        for n, v in zip(nums, vals))
        body = f'<div class="ladder"><div class="rail"></div>{ticks}</div><div class="lower small">{os_}</div>'
    elif st == "end_card":
        bg = plain
        mark = f'<img class="logo-big" src="{logo}">' if logo else ""
        body = f'<div class="center">{mark}<h1>{os_}</h1><div class="brand">Sherpa Academy · Pocket FM</div></div>'
    elif img:
        body = f'<div class="lower">{os_}</div>'
    else:
        ws = (f.get("on_screen") or "").split("\n")
        lines = "<br>".join(" ".join(f'<span class="w">{hi(w, f.get("highlight"))}</span>' for w in ln.split()) for ln in ws)
        body = f'<div class="center"><h2 class="kin">{lines}</h2></div>'
    chrome = (f'<div class="chrome">{f"<img class=logo src={chr(34)}{logo}{chr(34)}>" if logo else "<span class=wordmark>Sherpa Academy</span>"}'
              f'<span class="chap">{esc(chapter)}</span></div>') if st != "end_card" else ""
    return (f'<div class="clip scene" id="s{i}" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="0">'
            f'{bg}<div class="shade"></div>{chrome}{body}</div>')


CSS = """
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:var(--ground)}
.clip{position:absolute;inset:0;overflow:hidden}
.bg{position:absolute;inset:-2%;width:104%;height:104%;object-fit:cover}
.grad{background:radial-gradient(120% 90% at 30% 20%,var(--purple) 0%,var(--blue) 45%,var(--ground) 100%)}
.orb{position:absolute;border-radius:50%;filter:blur(60px);opacity:.45}
.o1{width:620px;height:620px;left:-120px;top:-160px;background:var(--purple)}
.o2{width:520px;height:520px;right:-100px;bottom:-140px;background:var(--red);opacity:.32}
.o3{width:360px;height:360px;right:380px;top:120px;background:var(--gold);opacity:.12}
.wave{position:absolute;left:0;right:0;bottom:120px;width:100%;height:200px;opacity:.22}
.wave path{fill:none;stroke:var(--gold);stroke-width:3}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,11,16,.10) 0%,rgba(14,11,16,.50) 100%)}
.chrome{position:absolute;left:80px;right:80px;top:56px;display:flex;justify-content:space-between;align-items:center;z-index:5}
.logo{height:44px;mix-blend-mode:screen}.wordmark{font:600 28px var(--display);color:var(--ink);letter-spacing:.04em}
.chap{font:600 24px var(--display);color:var(--muted);text-transform:uppercase;letter-spacing:.16em}
.center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 160px}
h1{font:700 92px/1.08 var(--display);color:var(--ink);margin:0;letter-spacing:-.02em}
h2{font:650 84px/1.14 var(--display);color:var(--ink);margin:0;letter-spacing:-.015em}
.kin .w{display:inline-block}
.k{color:var(--gold)}
.lbl{font:600 30px var(--display);color:var(--gold);text-transform:uppercase;letter-spacing:.16em;margin-bottom:22px}
.step{position:absolute;inset:0;display:flex;align-items:center;padding:0 140px;gap:80px}
.num{font:800 440px/1 var(--display);color:transparent;-webkit-text-stroke:4px var(--gold);opacity:.9;min-width:300px;text-align:center}
.stxt{flex:1}.stxt h1{text-align:left}
.chips{display:flex;flex-wrap:wrap;gap:18px;margin-top:34px}
.chip{font:600 40px var(--display);color:var(--ink);padding:14px 26px;border-radius:999px;background:rgba(244,238,230,.10);border:2px solid rgba(244,238,230,.18)}
.chip.big{font-size:52px;padding:18px 32px}
.dots{display:flex;gap:14px;margin-top:44px}.dots i{width:18px;height:18px;border-radius:50%;background:rgba(244,238,230,.22)}.dots i.on{background:var(--gold)}
.lower{position:absolute;left:120px;right:120px;bottom:110px;font:650 60px/1.15 var(--display);color:var(--ink);text-shadow:0 4px 30px rgba(0,0,0,.6)}
.lower.small{font-size:52px;text-align:center}
.quote{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 220px}
.qm{font:700 260px/0.6 var(--excerpt);color:var(--gold);opacity:.8;margin-bottom:10px}
.tag{font:700 30px var(--display);color:var(--gold);letter-spacing:.14em;text-transform:uppercase;margin-bottom:26px}
.quote p{font:italic 500 70px/1.25 var(--excerpt);color:var(--ink);text-align:center;margin:0;text-shadow:0 4px 30px rgba(0,0,0,.7)}
.screen{position:absolute;left:50%;top:47%;width:1120px;transform:translate(-50%,-50%);border-radius:22px;overflow:hidden;box-shadow:0 30px 90px rgba(0,0,0,.6);border:2px solid rgba(255,255,255,.12);background:#16121a}
.screen .bar{height:44px;display:flex;align-items:center;gap:10px;padding:0 18px;background:#1d1822}
.screen .bar i{width:14px;height:14px;border-radius:50%;background:rgba(244,238,230,.25)}
.screen .bar span{margin-left:18px;font:500 20px var(--display);color:var(--muted)}
.screen img{display:block;width:100%}
.flow{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:26px;padding:0 100px}
.node{flex:0 1 330px;min-height:220px;display:flex;flex-direction:column;justify-content:center;gap:14px;padding:30px;border-radius:26px;
  background:rgba(244,238,230,.08);border:2px solid rgba(242,169,59,.45);font:650 44px/1.15 var(--display);color:var(--ink);text-align:center}
.node b{font:800 34px var(--display);color:var(--ground);background:var(--gold);width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto}
.arrow{font:700 64px var(--display);color:var(--gold)}
.split{position:absolute;inset:0;display:flex}
.half{flex:1;display:flex;align-items:center;justify-content:center;padding:0 110px}
.half p{font:700 72px/1.15 var(--display);color:var(--ink);text-align:center;margin:0}
.half.l{background:rgba(14,11,16,.45)}.half.l p{color:var(--muted)}
.half.r{background:rgba(242,169,59,.10)}
.vs{position:absolute;left:50%;top:12%;bottom:12%;width:4px;background:var(--gold);transform:translateX(-50%)}
.ladder{position:absolute;left:140px;right:140px;top:42%;height:200px}
.rail{position:absolute;left:0;right:0;top:96px;height:8px;border-radius:4px;background:linear-gradient(90deg,rgba(242,169,59,.3),var(--gold))}
.tick{position:absolute;top:70px;width:60px;height:60px;margin-left:-30px;border-radius:50%;background:var(--gold);box-shadow:0 0 0 10px rgba(242,169,59,.2)}
.tick span{position:absolute;top:-78px;left:50%;transform:translateX(-50%);white-space:nowrap;font:700 48px var(--display);color:var(--ink)}
.dtitle{position:absolute;left:0;right:0;top:200px;text-align:center;font:700 64px var(--display);color:var(--ink)}
.logo-big{height:120px;margin-bottom:50px;mix-blend-mode:screen}
.brand{margin-top:40px;font:500 34px var(--display);color:var(--muted);letter-spacing:.06em}
.progress{position:absolute;left:0;bottom:0;height:8px;background:var(--gold);z-index:9}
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
    total_steps = sum(1 for f in sb["frames"] if f["scene_type"] == "step_card")
    logo = None
    if LOGO.exists():
        shutil.copy(LOGO, d / "assets" / "sherpa_logo.png"); logo = "assets/sherpa_logo.png"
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
        clips.append(scene_html(f, i, t, dur, assets, steps, f.get("chapter") or "", logo, total_steps,
                                sb["frames"][i - 2] if i > 1 else None))
        if line.get("file"):
            a = d / "assets" / f"vo_{i}.wav"; shutil.copy(ctx.run_dir / line["file"], a)
            audio.append(f'<audio src="assets/vo_{i}.wav" data-start="{t + 0.15:.2f}" data-duration="{line["seconds"]:.2f}" data-volume="1"></audio>')
        a0 = t + 0.05
        tl.append(f'tl.from("#s{i} .lower,#s{i} .quote,#s{i} .screen,#s{i} .stxt h1,#s{i} .lbl,#s{i} .center h1,#s{i} .logo-big",'
                  f'{{opacity:0,y:28,duration:0.5,ease:"power2.out",stagger:0.08}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .num",{{opacity:0,scale:0.7,duration:0.6,ease:"back.out(1.6)"}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .chip,#s{i} .dots i",{{opacity:0,y:16,duration:0.35,stagger:0.12}},{a0 + 0.35:.2f});')
        tl.append(f'tl.from("#s{i} .kin .w",{{opacity:0,y:30,duration:0.35,stagger:0.09,ease:"power2.out"}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .node",{{opacity:0,y:40,duration:0.45,stagger:{min(0.5, dur / 8):.2f},ease:"power2.out"}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .arrow",{{opacity:0,x:-20,duration:0.3,stagger:{min(0.5, dur / 8):.2f}}},{a0 + 0.25:.2f});')
        tl.append(f'tl.from("#s{i} .half.l",{{xPercent:-100,duration:0.6,ease:"power3.out"}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .half.r",{{xPercent:100,duration:0.6,ease:"power3.out"}},{a0 + 0.5:.2f});')
        tl.append(f'tl.from("#s{i} .vs",{{scaleY:0,duration:0.5}},{a0 + 0.4:.2f});')
        tl.append(f'tl.from("#s{i} .rail",{{scaleX:0,transformOrigin:"left center",duration:0.8,ease:"power2.out"}},{a0:.2f});')
        tl.append(f'tl.from("#s{i} .tick",{{opacity:0,scale:0,duration:0.35,stagger:{min(0.6, dur / 7):.2f},ease:"back.out(2)"}},{a0 + 0.4:.2f});')
        tl.append(f'tl.fromTo("#s{i} .o1",{{x:0,y:0}},{{x:80,y:40,duration:{dur:.2f},ease:"none"}},{t:.2f});')
        tl.append(f'tl.fromTo("#s{i} .o2",{{x:0,y:0}},{{x:-70,y:-30,duration:{dur:.2f},ease:"none"}},{t:.2f});')
        tl.append(f'tl.fromTo("#s{i} .wave",{{x:0}},{{x:-160,duration:{dur:.2f},ease:"none"}},{t:.2f});')
        if assets.get("image") or assets.get("screen"):
            tl.append(f'tl.fromTo("#s{i} .bg,#s{i} .screen img",{{scale:1}},{{scale:1.08,duration:{dur:.2f},ease:"none"}},{t:.2f});')
        f["render_start_s"], f["render_duration_s"] = round(t, 2), dur
        t += dur
    clips.append(f'<div class="clip" data-start="0" data-duration="{t:.2f}" data-track-index="1"><div class="progress" id="prog"></div></div>')
    tl.append(f'tl.fromTo("#prog",{{width:"0%"}},{{width:"100%",duration:{t:.2f},ease:"none"}},0);')
    if music:
        shutil.copy(music, d / "assets" / "music.wav")
        audio.append(f'<audio src="assets/music.wav" data-start="0" data-duration="{t:.2f}" data-volume="0.16"></audio>')
    root = ":root{" + f"--ground:{style['ground']};--ink:{style['ink']};--muted:{style['ink_muted']};--gold:{style['accent_gold']};" \
           f"--purple:{style['accent_purple']};--blue:{style['accent_blue']};--red:{style['accent_red']};--display:Inter,'Helvetica Neue',Arial,sans-serif;--excerpt:Georgia,serif" + "}"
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
