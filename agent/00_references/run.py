"""Stage 00, references. Not part of a per-article run.

What happened: the six references were chosen and measured once, before the build, with vidIQ. Their numbers
are the 15 settings marked `source: reference` in config/brief.yaml, each with its evidence.

What this stub is for: frame-accurate measurement (yt-dlp, faster-whisper, PySceneDetect, FFmpeg) writing
references/measurements.csv, then printing the bands. It has not run, because YouTube blocks GitHub's machines,
so references/measurements.csv does not exist yet."""
from __future__ import annotations
import csv
from ..core import ROOT

if __name__ == "__main__":
    rows = list(csv.DictReader(open(ROOT / "references" / "measurements.csv")))
    for r in rows:
        print(r.get("ref_id"), r.get("wpm"), r.get("first_actionable_s"), r.get("mean_shot_s"), r.get("method"))
