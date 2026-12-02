"""Stage 13, library checks: edit distance (first draft vs final), staleness index, registry roll-up."""
from __future__ import annotations
import json

from rapidfuzz import fuzz

from ..core import ROOT

START = "Updating the library: how much the checks changed the script, and which articles each video depends on."


def run(ctx):
    d = ctx.run_dir / "06_screenplay"
    first = json.loads((d / "screenplay_first_draft.json").read_text()) if (d / "screenplay_first_draft.json").exists() else None
    final = json.loads((d / "screenplay.json").read_text())
    dist = None
    if first:
        a = " ".join(s.get("vo", "") for s in first["scenes"]); b = " ".join(s.get("vo", "") for s in final["scenes"])
        dist = round(1 - fuzz.ratio(a, b) / 100, 3)
        ctx.log.emit("13_library", "decision", f"The checks changed {dist:.0%} of the voiceover between first draft and final.", {"edit_distance": dist})
    lib = ROOT / "data" / "library.json"
    idx = json.loads(lib.read_text()) if lib.exists() else {}
    raw = ctx.read_json("01_fetch", "raw.json")
    idx[ctx.slug] = {"run": ctx.run_id, "source_hash": raw["hash"], "fetched_at": raw.get("fetched_at"), "edit_distance": dist}
    lib.write_text(json.dumps(idx, indent=2))
    card = ctx.run_dir / "package" / "scorecard.json"
    if card.exists():
        c = json.loads(card.read_text()); c["edit_distance"] = dist; card.write_text(json.dumps(c, indent=2))
