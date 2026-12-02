"""Stage 13, library checks: edit distance (first draft vs final), staleness index, registry roll-up."""
from __future__ import annotations
import json

from rapidfuzz import fuzz

from ..core import ROOT, load_yaml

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

    _content_notes(ctx, raw)


def _content_notes(ctx, raw):
    """Balaji, 3 Dec: the articles are the source of truth, 'unless you find a typo, then let me know'.
    Writes content_notes.md for the content team: registry conflicts this article touches, and
    possible typos. Nothing is auto-corrected; the video always quotes its own article."""
    text = json.dumps(raw).lower()
    notes = []
    for c in load_yaml("canonical_terms.yaml").get("conflicts", []):
        hits = [v for v in c["variants"] if v.split(" (")[0].lower() in text]
        if hits:
            notes.append(f"- **{c['claim']}**: this article says {', '.join(hits)}; other articles say "
                         f"{', '.join(v for v in c['variants'] if v not in hits)}.")
    if not notes:
        return
    out = ctx.run_dir / "package" / "content_notes.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("# Notes for the content team\n\nThe video quotes this article as written. "
                   "These may be typos or inconsistencies worth a look:\n\n" + "\n".join(notes) + "\n")
    ctx.log.emit("13_library", "decision", f"Found {len(notes)} possible inconsistency(ies) to report to the content team. "
                 "The video still quotes this article as written.", {"notes": notes})
