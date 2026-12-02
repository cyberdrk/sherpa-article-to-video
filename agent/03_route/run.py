"""Stage 03, route. Owner: code, so two similar articles always get the same format, for a reason anyone can read."""
from __future__ import annotations
import csv

from ..core import ROOT, load_yaml

START = "Choosing the format from the article's length and topic."


def route(slug: str, read_min: int | None, routing: dict) -> tuple[str, str]:
    ov = routing.get("overrides", {})
    if slug in ov:
        return ov[slug], f"rule override for '{slug}'"
    for club, members in routing.get("clubs", {}).items():
        if slug in members:
            return "club", f"short read; clubbed with {', '.join(m for m in members if m != slug)} ({club})"
    if read_min is None:
        return "explainer", "read time unknown; default explainer"
    if read_min >= routing["long_chaptered"]["read_min_at_least"]:
        return "long_chaptered", f"{read_min}-minute read: one chaptered video up to 7 minutes"
    if read_min <= routing["club"]["read_min_at_most"]:
        return "club", f"{read_min}-minute read: clubbed or infographic"
    return "explainer", f"{read_min}-minute read: 3 to 4 minute explainer"


def inventory_row(slug: str) -> dict | None:
    with open(ROOT / "data" / "inventory.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["slug"] == slug:
                return row
    return None


def run(ctx):
    ir = ctx.read_json("02_structure", "article_ir.json")
    routing = load_yaml("routing.yaml")
    fmt, why = route(ctx.slug, ir["meta"]["read_min"], routing)
    lo, hi = ctx.brief["format"]["runtime_s"]["value"]
    if fmt == "long_chaptered":
        hi = routing["long_chaptered"]["max_runtime_s"]
    if ctx.slug in routing.get("test_runtime", {}):
        lo, hi = routing["test_runtime"][ctx.slug]
    inv = inventory_row(ctx.slug) or {}
    plan = {"format": fmt, "reason": why, "runtime_s": [lo, hi], "read_min": ir["meta"]["read_min"],
            "topic": ir["meta"].get("topic") or inv.get("topic"),
            "needs_sherpa_ui": inv.get("needs_sherpa_ui", "N").startswith("Y"),
            "money_article": inv.get("money_or_contract", "N").startswith("Y"),
            "inventory_notes": inv.get("notes", "")}
    ctx.write_json("03_route", "route.json", plan)
    ctx.log.emit("03_route", "decision", f"Format: {fmt.replace('_', ' ')}, {lo // 60}:{lo % 60:02d} to {hi // 60}:{hi % 60:02d}. Why: {why}.", plan)
