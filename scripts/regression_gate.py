"""Regression gate: re-run each golden article through step 7 with the current rules, and compare it with its baseline.

python scripts/regression_gate.py --dry-run     compares the baseline with itself (free; checks the gate works)
python scripts/regression_gate.py               runs every golden article to step 7 (paid where answers are not saved)
python scripts/regression_gate.py --only s02_gold

The comparison is per article. A change that fixes three articles and breaks two is a failing gate.
Exit code 1 if any article regresses. The report goes to reports/gate_report.json and reports/gate_report.md.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import golden  # noqa: E402

ROOT = golden.ROOT
LOCAL_SHARE_DROP = 0.05      # a fall of more than 5 points in sentences the local checker confirms


def compare(base: dict, new: dict) -> tuple[list[str], list[str]]:
    """Return (regressions, improvements) for one article, as plain sentences."""
    worse, better = [], []
    if new.get("held") and not base.get("held"):
        worse.append("the run held")
    if base.get("coverage") is not None and (new.get("coverage") or 0) < base["coverage"] - 1e-9:
        worse.append(f"coverage fell from {base['coverage']:.0%} to {(new.get('coverage') or 0):.0%}")
    b, n = base.get("local_share"), new.get("local_share")
    if b is not None and n is not None:
        if n < b - LOCAL_SHARE_DROP:
            worse.append(f"local checker share fell from {b:.0%} to {n:.0%}")
        elif n > b + LOCAL_SHARE_DROP:
            better.append(f"local checker share rose from {b:.0%} to {n:.0%}")
    if new.get("code_problems", 0) > base.get("code_problems", 0):
        worse.append(f"code check problems rose from {base.get('code_problems', 0)} to {new['code_problems']}")
    wb, wn = base.get("words_before_first_step", 0), new.get("words_before_first_step", 0)
    if wn > golden.FIRST_STEP_WORDS_MAX and wn > wb:
        worse.append(f"{wn} words before the first step, over the {golden.FIRST_STEP_WORDS_MAX}-word limit")
    if base.get("in_band") and not new.get("in_band"):
        worse.append(f"planned length {new.get('planned_s')} s left the band {new.get('band_s')}")
    if base.get("steps") and base.get("recaps") == base.get("steps") and new.get("recaps") != new.get("steps"):
        worse.append(f"{new.get('recaps')} recaps for {new.get('steps')} steps")
    if not base.get("in_band") and new.get("in_band"):
        better.append("planned length moved into its band")
    return worse, better


def run_article(run_id: str, url: str, tag: str) -> Path:
    """Run one golden article through step 7 in a throwaway folder. Stops before any approval or media."""
    from agent import orchestrator
    gate_id = f"gate_{run_id}_{tag}"
    try:
        ctx = orchestrator.run(url, until="07_verify", run_id=gate_id)
        return ctx.run_dir
    except Exception as e:             # a crash is a regression; the folder still holds the event log
        print(f"{gate_id} crashed: {type(e).__name__}: {e}")
        return ROOT / "runs" / gate_id


def report(rows: list[dict]) -> str:
    bad = [r for r in rows if r["worse"]]
    lines = [f"# Regression gate: {'FAIL' if bad else 'PASS'}", "",
             f"{len(rows)} golden articles, {len(bad)} regressed. Compared article by article with reports/golden_baseline.json.", "",
             "| Article | Result | What changed |", "|---|---|---|"]
    for r in rows:
        what = "; ".join(r["worse"]) or "; ".join(r["better"]) or "no change"
        lines.append(f"| {r['run']} | {'regressed' if r['worse'] else 'pass'} | {what} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="compare the baseline with itself; runs nothing")
    ap.add_argument("--only", default="", help="comma-separated run ids from the golden set")
    ap.add_argument("--tag", default="", help="suffix for the throwaway run folders, such as a commit sha")
    a = ap.parse_args()
    path = ROOT / "reports" / "golden_baseline.json"
    base = json.loads(path.read_text()) if path.exists() else golden.baseline()
    picks = [x for x in a.only.split(",") if x] or list(base)
    tag = a.tag or subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rows = []
    for rid in picks:
        b = base[rid]
        new = b if a.dry_run else golden.measure(run_article(rid, b["url"], tag))
        worse, better = compare(b, new)
        rows.append({"run": rid, "worse": worse, "better": better, "new": new})
    (ROOT / "reports" / "gate_report.json").write_text(json.dumps(rows, indent=1))
    md = report(rows)
    (ROOT / "reports" / "gate_report.md").write_text(md)
    print(md)
    return 1 if any(r["worse"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
