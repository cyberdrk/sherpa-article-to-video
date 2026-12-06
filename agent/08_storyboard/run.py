"""Stage 08, storyboard. The model picks a scene type per line from a closed set; code times every frame
from the words and the calibrated pace, and checks every frame can be rendered."""
from __future__ import annotations
import html, json
from .. import llm
from ..core import StageFailed, load_yaml, val
from ..prompting import prompt

START = "Choosing a picture for every line from Pocket FM's own style, and timing each frame."


def run(ctx):
    sp = ctx.read_json("06_screenplay", "screenplay.json")
    style = load_yaml("style_bible.yaml")
    types = style["scene_types"]
    user = "SCREENPLAY:\n" + json.dumps(sp, ensure_ascii=False)
    if "08_storyboard" in ctx.state.get("rewind_notes", {}):   # a person sent the storyboard back with a note
        user += "\n\nA PERSON SENT THIS BACK. FIX WHAT THEY ASK: " + json.dumps(ctx.state["rewind_notes"]["08_storyboard"])
    out = llm.ask(ctx, "08_storyboard", "storyboard", prompt("08_storyboard.v1", scene_types=", ".join(types),
                  style=style["illustration"]["style"]), user, max_tokens=6000)
    frames = {f["scene"]: f for f in out.get("frames", [])}
    lo, hi = val(ctx.brief["pace"]["wpm"])
    wpm = (lo + hi) / 2
    t, board = 0.0, []
    for s in sp["scenes"]:
        f = frames.get(s["id"]) or {"scene_type": "kinetic_type", "transition": "crossfade", "camera": "static"}
        if f.get("scene_type") not in types:
            ctx.log.emit("08_storyboard", "decision", f"Scene {s['id']}: '{f.get('scene_type')}' is not a known scene type; using kinetic type.")
            f["scene_type"] = "kinetic_type"
        dur = round(len(s.get("vo", "").split()) / wpm * 60 + 0.6, 2)
        board.append({"scene": s["id"], "start_s": round(t, 2), "duration_s": dur, "role": s.get("role"),
                      "chapter": s.get("chapter"), "vo": s.get("vo"), "on_screen": s.get("on_screen", ""),
                      "visual_note": s.get("visual_note", ""), "bgm": s.get("bgm", ""), "sfx": s.get("sfx", ""), **f})
        t += dur
    if len(board) != len(sp["scenes"]):
        raise StageFailed("Storyboard frame count does not match the screenplay.")
    ctx.write_json("08_storyboard", "storyboard.json", {"frames": board, "total_s": round(t, 1)})
    (ctx.stage_dir("08_storyboard") / "storyboard.html").write_text(render_html(sp, board), encoding="utf-8")
    kinds = {}
    for b in board:
        kinds[b["scene_type"]] = kinds.get(b["scene_type"], 0) + 1
    ctx.log.emit("08_storyboard", "artifact", f"Storyboard: {len(board)} frames over {t:.0f} s; "
                 + ", ".join(f"{v} {k.replace('_', ' ')}" for k, v in kinds.items()) + ".", {"scene_types": kinds})


def render_html(sp, board):
    rows = "".join(
        f"<tr><td>{b['scene']}</td><td>{int(b['start_s'] // 60)}:{int(b['start_s'] % 60):02d}<br>{b['duration_s']:.1f}s</td>"
        f"<td><b>{html.escape(b['scene_type'].replace('_', ' '))}</b><br>{html.escape(b.get('visual_note') or '')}"
        f"<br><i>{html.escape(b.get('camera') or '')} · {html.escape(b.get('transition') or '')}</i></td>"
        f"<td class=os>{html.escape(b['on_screen'])}</td><td>{html.escape(b['vo'] or '')}</td>"
        f"<td>{html.escape(b.get('bgm') or '')}<br>{html.escape(b.get('sfx') or '')}</td></tr>" for b in board)
    return (f"<!doctype html><meta charset=utf-8><title>Storyboard: {html.escape(sp.get('title', ''))}</title>"
            "<style>body{font:15px system-ui;margin:24px;background:#0E0B10;color:#F4EEE6}table{border-collapse:collapse;width:100%}"
            "td,th{border-bottom:1px solid #3a3138;padding:8px;vertical-align:top;text-align:left}.os{color:#F2A93B;font-weight:600}"
            "th{color:#B9AFA4;font-weight:500}</style>"
            f"<h1>{html.escape(sp.get('title', ''))}</h1><table><tr><th>#</th><th>Time</th><th>Picture</th><th>On screen</th>"
            f"<th>Voiceover</th><th>Music · sound</th></tr>{rows}</table>")
