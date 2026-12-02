"""Stage 04, extract. Owner: a model, because recognising a claim, its certainty and its risk is reading comprehension."""
from __future__ import annotations
from .. import llm
from ..core import StageFailed
from ..prompting import blocks_view, prompt

START = "Listing every claim, step and example, each tied to the blocks it came from."


def run(ctx):
    ir = ctx.read_json("02_structure", "article_ir.json")
    ids = {b["id"] for b in ir["blocks"]}
    ledger = llm.ask(ctx, "04_extract", "fact ledger", prompt("04_extract.v1"),
                     "ARTICLE BLOCKS:\n\n" + blocks_view(ir), provider="anthropic", max_tokens=8000)
    bad = [i for sec in ("key_points", "steps", "examples", "claims", "disclaimers") for it in ledger.get(sec, [])
           for i in it.get("cites", []) if i not in ids]
    if bad:
        raise StageFailed(f"The ledger cites blocks that do not exist: {sorted(set(bad))[:8]}")
    made = [c for c in ledger.get("claims", []) if c.get("certainty") == "illustrative"]
    ctx.write_json("04_extract", "ledger.json", ledger)
    ctx.log.emit("04_extract", "artifact",
                 f"Ledger: {len(ledger.get('key_points', []))} key points, {len(ledger.get('steps', []))} steps, "
                 f"{len(ledger.get('examples', []))} examples, {len(ledger.get('claims', []))} claims "
                 f"({len(made)} from made-up examples), {len(ledger.get('uncertainties', []))} doubts.",
                 {"core_idea": ledger.get("core_idea"), "uncertainties": ledger.get("uncertainties", [])})
