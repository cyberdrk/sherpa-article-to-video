"""Stage 06, screenplay. Owner: a model, because writing for the ear is craft. Code sets the word budget."""
from __future__ import annotations
import json
from .. import llm
from ..core import StageFailed, val
from ..prompting import blocks_view, prompt

START = "Writing the two-column screenplay: what we hear, what we see."


def _wpm(ctx):
    cal = val(ctx.brief["voice"]["calibrated_speed"])
    lo, hi = val(ctx.brief["pace"]["wpm"])
    return (lo + hi) / 2


def run(ctx):
    ir = ctx.read_json("02_structure", "article_ir.json")
    plan = ctx.read_json("05_plan", "plan.json")
    route = ctx.read_json("03_route", "route.json")
    lo, hi = route["runtime_s"]
    wpm = _wpm(ctx)
    words_lo, words_hi = int(lo / 60 * wpm * 0.9), int(hi / 60 * wpm * 0.92)
    note = ctx.state.get("rewind_notes", {}).get("06_screenplay")
    system = prompt("06_screenplay.v1", words_lo=words_lo, words_hi=words_hi, wpm=int(wpm),
                    banned=", ".join(val(ctx.brief["language"]["banned_words"])))
    user = ("PLAN:\n" + json.dumps(plan, ensure_ascii=False) + "\n\nFORMAT: " + route["format"] +
            "\n\nARTICLE BLOCKS:\n\n" + blocks_view(ir))
    if note:
        user += "\n\nA LATER STAGE SENT THIS BACK, FIX IT: " + json.dumps(note, ensure_ascii=False)
    sp = llm.ask(ctx, "06_screenplay", "screenplay draft", system, user, max_tokens=32000, require=("scenes",))
    if not sp.get("scenes"):
        raise StageFailed("The screenplay came back with no scenes.")
    words = sum(len(s.get("vo", "").split()) for s in sp["scenes"])
    if words < words_lo * 0.85 or words > words_hi * 1.1:   # fix the length here, before the checks
        ctx.log.emit("06_screenplay", "repair", f"The draft has {words} spoken words; the band needs {words_lo} to {words_hi}. "
                     "Asking for a draft of the right length.", {"words": words, "band": [words_lo, words_hi]})
        user2 = user + (f"\n\nYOUR LAST DRAFT HAD {words} SPOKEN WORDS. Write {words_lo} to {words_hi} spoken words in total. "
                        "Use more of the article's own steps and examples to fill it; do not pad, repeat or invent.")
        sp2 = llm.ask(ctx, "06_screenplay", "screenplay draft (length fix)", system, user2, max_tokens=32000, require=("scenes",))
        if sp2.get("scenes"):
            sp = sp2
    ctx.write_json("06_screenplay", "screenplay_first_draft.json", sp) if not (ctx.run_dir / "06_screenplay" / "screenplay_first_draft.json").exists() else None
    ctx.write_json("06_screenplay", "screenplay.json", sp)
    words = sum(len(s.get("vo", "").split()) for s in sp["scenes"])
    ctx.log.emit("06_screenplay", "artifact", f"Screenplay: {len(sp['scenes'])} scenes, {len(sp.get('chapters', []))} chapters, {words} words "
                 f"(budget {words_lo} to {words_hi}).", {"title": sp.get("title"), "words": words})


def repair(ctx, scene_ids, problems):
    ir = ctx.read_json("02_structure", "article_ir.json")
    sp = ctx.read_json("06_screenplay", "screenplay.json")
    bad = [s for s in sp["scenes"] if s["id"] in scene_ids]
    cited = sorted({c for s in bad for c in s.get("cites", [])})
    user = ("SCREENPLAY:\n" + json.dumps(sp, ensure_ascii=False) + "\n\nPROBLEMS:\n" +
            "\n".join(f"- scene {p['scene']}: {p['say']}" for p in problems if p.get("scene") in scene_ids) +
            "\n\nBLOCKS CITED BY THESE SCENES:\n\n" + blocks_view(ir, cited or None))
    system = prompt("06_screenplay.v1", words_lo=0, words_hi=99999, wpm=int(_wpm(ctx)),
                    banned=", ".join(val(ctx.brief["language"]["banned_words"]))) + "\n\n" + prompt("06_repair.v1")
    out = llm.ask(ctx, "06_screenplay", f"repair scenes {scene_ids}", system, user, max_tokens=6000)
    new = {s["id"]: s for s in out.get("scenes", [])}
    sp["scenes"] = [new.get(s["id"], s) for s in sp["scenes"]]
    ctx.write_json("06_screenplay", "screenplay.json", sp)
