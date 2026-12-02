"""Stage 00, references. Not part of a per-article run: the library is built in advance and refreshed monthly
(python -m agent.00_references.run). It reads references/measurements.csv and prints the bands used in brief.yaml."""
from __future__ import annotations
import csv
from ..core import ROOT

if __name__ == "__main__":
    rows = list(csv.DictReader(open(ROOT / "references" / "measurements.csv")))
    for r in rows:
        print(r.get("ref_id"), r.get("wpm"), r.get("first_actionable_s"), r.get("mean_shot_s"), r.get("method"))
