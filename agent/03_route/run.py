"""Stage 03, route. Owner: code, so two similar articles always get the same format, for a reason anyone can read."""
from __future__ import annotations
import csv

from ..core import ROOT, load_yaml

START = "Choosing the format from the article's length and topic."


def route(slug: str, read_min: int | None, routing: dict) -> tuple[str, str]:
    ov = routing.get("overrides", {})
    if slug in ov:
        return ov[slug], f"rule override for '{slug}'"
    if read_min is None:
        return "explainer", "read time unknown; default explainer"
    if read_min <= routing["image_only"]["read_min_at_most"]:
        return "image_only", f"{read_min}-minute read: too short to merit a video, so an image instead (out of scope)"
    if read_min >= routing["long_chaptered"]["read_min_at_least"]:
        return "long_chaptered", f"{read_min}-minute read: one chaptered video up to 7 minutes"
    return "explainer", f"{read_min}-minute read: explainer, length set by its module"


def runtime_band(fmt: str, topic: str | None, read_min: int | None, routing: dict) -> list[int]:
    """Module band, narrowed by read time: short reads sit low in the band, long reads high."""
    lo, hi = routing.get("module_profiles", {}).get(topic or "", routing["default_profile"])["runtime_s"]
    if fmt == "long_chaptered":
        return [hi, routing["long_chaptered"]["max_runtime_s"]]
    if read_min is not None and hi - lo >= 60:
        lo_r, hi_r = routing["explainer"]["read_min"]
        t = max(0.0, min(1.0, (read_min - lo_r) / max(1, hi_r - lo_r)))
        mid = lo + t * (hi - lo)
        lo, hi = int(max(lo, mid - 45)), int(min(hi, mid + 45))
    return [lo, hi]


def inventory_row(slug: str) -> dict | None:
    with open(ROOT / "data" / "inventory.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["slug"] == slug:
                return row
    return None


def run(ctx):
    ir = ctx.read_json("02_structure", "article_ir.json")
    routing = load_yaml("routing.yaml")
    inv = inventory_row(ctx.slug) or {}
    topic = ir["meta"].get("topic") or inv.get("topic")
    fmt, why = route(ctx.slug, ir["meta"]["read_min"], routing)
    lo, hi = runtime_band(fmt, topic, ir["meta"]["read_min"], routing)
    if ctx.slug in routing.get("test_runtime", {}):
        lo, hi = routing["test_runtime"][ctx.slug]
    plan = {"format": fmt, "reason": why, "runtime_s": [lo, hi], "read_min": ir["meta"]["read_min"],
            "topic": topic,
            "module_band_why": routing.get("module_profiles", {}).get(topic or "", {}).get("why", "default band"),
            "needs_sherpa_ui": inv.get("needs_sherpa_ui", "N").startswith("Y"),
            "money_article": inv.get("money_or_contract", "N").startswith("Y"),
            "inventory_notes": inv.get("notes", "")}
    ctx.write_json("03_route", "route.json", plan)
    if fmt == "image_only":
        ctx.log.emit("03_route", "decision", f"No video for this one. Why: {why}.", plan)
        return
    ctx.log.emit("03_route", "decision", f"Format: {fmt.replace('_', ' ')}, {lo // 60}:{lo % 60:02d} to {hi // 60}:{hi % 60:02d}. Why: {why}; {plan['module_band_why']}.", plan)
