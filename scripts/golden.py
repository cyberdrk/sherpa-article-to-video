"""Golden set: the articles whose scripts a person approved, and what their checked scripts measured.

python scripts/golden.py        writes reports/golden_baseline.json from the committed runs. Free: it reads files only.

The regression gate (scripts/regression_gate.py) re-runs these articles through step 7 after a rule or prompt change
and compares each one with this baseline.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIRST_STEP_WORDS_MAX = 90     # brief.yaml structure.words_before_first_step_max
BAND_TOLERANCE = 0.15         # brief.yaml format.runtime_tolerance


def _json(p: Path) -> dict:
    return json.loads(p.read_text()) if p.exists() else {}


def golden_runs() -> list[dict]:
    """The five samples plus every live run a person approved at the final cut."""
    out = [{"run": s["run"], "url": s["url"]} for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text())
           if s.get("run", "").startswith("s0")]
    for d in sorted((ROOT / "runs").glob("live_*")):
        st = _json(d / "status.json")
        if st.get("status") == "done" and _json(d / "approvals" / "final_cut.json").get("approved"):
            out.append({"run": d.name, "url": st.get("url", "")})
    return out


def measure(run_dir: Path) -> dict:
    """What a checked script measures at step 7. Every field is comparable for a gate run that stops there."""
    sp = _json(run_dir / "06_screenplay" / "screenplay.json").get("scenes", [])
    v = _json(run_dir / "07_verify" / "verify.json")
    band = _json(run_dir / "03_route" / "route.json").get("runtime_s") or [0, 0]
    planned = (v.get("stats") or {}).get("planned_runtime_s") or 0
    before = 0
    for s in sp:
        if s.get("role") == "step":
            break
        before += len((s.get("vo") or "").split())
    st = _json(run_dir / "status.json")
    lo, hi = band[0] * (1 - BAND_TOLERANCE), band[1] * (1 + BAND_TOLERANCE)
    layers = v.get("layers") or {}
    return {
        "held": st.get("status") == "held",
        "scenes": len(sp),
        "vo_words": sum(len((s.get("vo") or "").split()) for s in sp),
        "planned_s": planned,
        "band_s": band,
        "in_band": bool(band[1]) and lo <= planned <= hi,
        "coverage": v.get("coverage"),
        "local_share": (layers.get("local_checker") or {}).get("supported_share"),
        "code_problems": len((layers.get("provenance_and_code") or {}).get("problems") or []),
        "words_before_first_step": before,
        "steps": sum(1 for s in sp if s.get("role") == "step"),
        "recaps": sum(1 for s in sp if s.get("role") == "recap"),
    }


def baseline() -> dict:
    return {g["run"]: {"url": g["url"], **measure(ROOT / "runs" / g["run"])} for g in golden_runs()}


def main() -> int:
    b = baseline()
    out = ROOT / "reports" / "golden_baseline.json"
    out.write_text(json.dumps(b, indent=1))
    print(f"{len(b)} golden articles written to {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
