"""Stage 05, plan. The model proposes; code checks coverage and logs every cut.
Producibility bias guard: 'hard to show' is never an accepted reason to cut."""
from __future__ import annotations
import json, re
from .. import llm
from ..core import StageFailed
from ..prompting import prompt

START = "Deciding what survives: one chapter per step, every cut logged with a reason."
BIAS = re.compile(r"hard to (show|visuali[sz]e|illustrate)|not visual|difficult to depict|no good visual", re.I)


def run(ctx):
    ir = ctx.read_json("02_structure", "article_ir.json")
    ledger = ctx.read_json("04_extract", "ledger.json")
    route = ctx.read_json("03_route", "route.json")
    summary = next((b for b in ir["blocks"] if b["type"] == "summary"), None)
    items = (summary or {}).get("items") or []
    lo, hi = route["runtime_s"]
    user = ("FORMAT: " + json.dumps(route) + "\n\nIN SHORT POINTS:\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(items)) +
            "\n\nFACT LEDGER:\n" + json.dumps(ledger, ensure_ascii=False))
    if "05_plan" in ctx.state.get("rewind_notes", {}):
        user += "\n\nA LATER STAGE SENT THIS BACK: " + json.dumps(ctx.state["rewind_notes"]["05_plan"])
    plan = llm.ask(ctx, "05_plan", "beat plan", prompt("05_plan.v1", runtime_lo=lo, runtime_hi=hi), user, max_tokens=4000)
    covered = {c.get("item") for c in plan.get("covers_in_short", [])}
    cut_items = " ".join(c.get("what", "") for c in plan.get("cuts", []))
    missing = [i + 1 for i in range(len(items)) if (i + 1) not in covered and str(i + 1) not in cut_items and items[i][:25] not in cut_items]
    if missing:
        raise StageFailed(f"'In short' point(s) {missing} are neither covered nor cut with a reason.", rewind_to="05_plan",
                          detail={"missing": missing})
    biased = [c for c in plan.get("cuts", []) if BIAS.search(c.get("why", ""))]
    if biased:
        raise StageFailed("A point was cut because it is hard to show; that is not an allowed reason.", rewind_to="05_plan",
                          detail={"cuts": biased})
    ctx.write_json("05_plan", "plan.json", plan)
    ctx.log.emit("05_plan", "decision", f"Plan: {len(plan['chapters'])} chapters; hook: \"{plan.get('hook_question', '')[:90]}\".",
                 {"chapters": [c["title"] for c in plan["chapters"]]})
    for c in plan.get("cuts", [])[:8]:
        ctx.log.emit("05_plan", "decision", f"Cut: {c.get('what', '')[:90].rstrip('.')}. Why: {c.get('why', '')[:90].rstrip('.')}.", c)
