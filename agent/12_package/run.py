"""Stage 12, package. Same files in the same places, every time, plus the scorecard."""
from __future__ import annotations
import json, shutil

from ..core import ROOT

START = "Packaging the screenplay, storyboard, video, captions, chapters, flags and scorecard."


def screenplay_md(sp, sb):
    by = {f["scene"]: f for f in sb["frames"]}
    rows = ["| # | Time | What we hear (VO) | What we see | Sound | Cites |", "|---|---|---|---|---|---|"]
    for s in sp["scenes"]:
        f = by.get(s["id"], {})
        t = f.get("render_start_s", f.get("start_s", 0))
        see = f"**{(f.get('scene_type') or '').replace('_', ' ')}**: {s.get('visual_note', '')}<br>On screen: *{s.get('on_screen', '')}*"
        rows.append(f"| {s['id']} | {int(t // 60)}:{int(t % 60):02d} | {s.get('vo', '')} | {see} | {s.get('bgm', '')} {s.get('sfx', '')} | {', '.join(s.get('cites', []))} |")
    chap = "\n".join(f"- {c['title']}" for c in sp.get("chapters", []))
    cuts = "\n".join(f"- {c.get('what')}: {c.get('why')}" for c in sp.get("cut_log", []))
    return f"# {sp.get('title', '')}\n\n## Chapters\n{chap}\n\n## Screenplay\n\n" + "\n".join(rows) + f"\n\n## What was cut, and why\n{cuts or '- nothing'}\n"


def run(ctx):
    pk = ctx.stage_dir("package")
    sp = ctx.read_json("06_screenplay", "screenplay.json")
    sb = ctx.read_json("08_storyboard", "storyboard.json")
    ver = ctx.read_json("07_verify", "verify.json")
    route = ctx.read_json("03_route", "route.json")
    (pk / "screenplay.md").write_text(screenplay_md(sp, sb), encoding="utf-8")
    shutil.copy(ctx.run_dir / "06_screenplay" / "screenplay.json", pk / "screenplay.json")
    shutil.copy(ctx.run_dir / "08_storyboard" / "storyboard.html", pk / "storyboard.html")
    shutil.copy(ctx.run_dir / "08_storyboard" / "storyboard.json", pk / "storyboard.json")
    m = ctx.run_dir / "11_master"
    for f in ("video.mp4", "captions.srt", "chapters.txt"):
        if (m / f).exists():
            shutil.copy(m / f, pk / f)
    flags = sp.get("flags", []) + [f"Registry: {x['note']}" for x in ver["layers"].get("registry", {}).get("flags", [])]
    (pk / "flags.md").write_text("# Flags for the content team\n\n" + "\n".join(f"- {x}" for x in flags) + "\n", encoding="utf-8")
    voice = ctx.read_json("09_voice", "voice.json") if (ctx.run_dir / "09_voice" / "voice.json").exists() else {}
    master = ctx.read_json("11_master", "master.json") if (m / "master.json").exists() else {}
    first_step = next((f.get("render_start_s") for f in sb["frames"] if f.get("role") == "step"), None)
    runtime = round(sum(f.get("render_duration_s", f["duration_s"]) for f in sb["frames"]), 1)
    card = {"run": ctx.run_id, "url": ctx.url, "format": route["format"], "runtime_s": runtime,
            "first_step_s": first_step, "chapters": len(sp.get("chapters", [])), "scenes": len(sp["scenes"]),
            "gates": ver["layers"], "coverage": ver.get("coverage"), "stats": ver.get("stats"),
            "voice": {k: voice.get(k) for k in ("engine", "measured_wpm", "speed")}, "master": master,
            "repairs": ctx.state.get("repairs", 0), "cost_usd": ctx.total_cost(), "stack": ctx.stack,
            "model_mode": ctx.model_mode}
    (pk / "scorecard.json").write_text(json.dumps(card, indent=2), encoding="utf-8")
    ctx.log.emit("12_package", "artifact", f"Package ready: runtime {runtime:.0f} s, first step at {first_step:.0f} s, "
                 f"{card['chapters']} chapters, cost ${card['cost_usd']:.2f}.", card)
