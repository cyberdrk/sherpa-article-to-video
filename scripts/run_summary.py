"""One summary line per run, read from the run files. Writes reports/run_summary.json.

Reads only. It never changes a run. The numbers feed the KPI panel on the report card page.
"""
import collections
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_site import spent  # noqa: E402

OUTSIDE = ("google", "openai")


def events(run_dir):
    f = run_dir / "events.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def summarise(run_dir):
    ev = events(run_dir)
    if not ev:
        return None
    sc_f = run_dir / "package" / "scorecard.json"
    sc = json.loads(sc_f.read_text()) if sc_f.exists() else {}
    rv = sc.get("gates", {}).get("reviewers", {})
    final_reviewers = rv.get("completed") or []
    holds = [e["say"].replace("Holding this article: ", "") for e in ev if e["type"] == "hold"]
    sendbacks = [e for e in ev if e["type"] == "rewind" and (e.get("detail") or {}).get("gate")]
    appr = {}
    for f in sorted((run_dir / "approvals").glob("*.json")) if (run_dir / "approvals").exists() else []:
        a = json.loads(f.read_text())
        appr[a.get("gate", f.stem)] = a.get("by", "")
    runtime = sc.get("runtime_s") or 0
    starts = [i for i, e in enumerate(ev) if e["type"] == "run_start"] or [0]
    bounds = starts[1:] + [len(ev)]
    ts = lambda e: datetime.datetime.fromisoformat(e["ts"].replace("Z", "+00:00"))
    machine_min = sum((ts(ev[b - 1]) - ts(ev[a])).total_seconds() for a, b in zip(starts, bounds)) / 60
    usd = round(spent(run_dir), 2)
    lc = sc.get("gates", {}).get("local_checker", {})
    return {
        "run": run_dir.name,
        "status": json.loads((run_dir / "status.json").read_text()).get("status") if (run_dir / "status.json").exists() else "",
        "attempts": sum(e["type"] == "run_start" for e in ev),
        "machine_minutes": round(machine_min, 1),
        "spend_usd": usd,
        "runtime_s": runtime,
        "usd_per_minute": round(usd / (runtime / 60), 2) if runtime else None,
        "final_reviewers": final_reviewers,
        "independent_review": any(r in OUTSIDE for r in final_reviewers),
        "supported_share": lc.get("supported_share"),
        "holds": len(holds),
        "hold_reasons": holds,
        "sent_back_by_person": len(sendbacks),
        "approved_by": appr,
    }


def hold_kind(reason):
    r = reason.lower()
    if "still fail after" in r:
        return "checks still failing after 5 repairs"
    if "429" in r or "401" in r or "quota" in r or "credit" in r:
        return "a provider account out of credit or refused"
    if "blocks found" in r or "re-reading" in r:
        return "the article page did not load fully"
    if "no scenes" in r:
        return "the model returned an empty screenplay"
    return "other"


def main():
    samples = [s["run"] for s in __import__("yaml").safe_load((ROOT / "config" / "samples.yaml").read_text()) if s.get("run")]
    rows = [r for r in (summarise(d) for d in sorted((ROOT / "runs").iterdir()) if d.is_dir()) if r]
    S = [r for r in rows if r["run"] in samples]
    n = len(S)
    mix = collections.Counter(hold_kind(h) for r in S for h in r["hold_reasons"])
    total_min = sum(r["runtime_s"] for r in S) / 60
    kpi = {
        "samples": n,
        "first_draft_pass": sum(r["sent_back_by_person"] == 0 for r in S),
        "runs_with_a_hold": sum(r["holds"] > 0 for r in S),
        "holds": sum(r["holds"] for r in S),
        "hold_mix": dict(mix.most_common()),
        "independent_review": sum(r["independent_review"] for r in S),
        "usd_per_minute": round(sum(r["spend_usd"] for r in S) / total_min, 2) if total_min else None,
        "attempts": sum(r["attempts"] for r in S),
        "machine_minutes": round(sum(r["machine_minutes"] for r in S) / n, 1) if n else None,
    }
    out = {"kpi": kpi, "runs": rows}
    (ROOT / "reports" / "run_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(kpi))


if __name__ == "__main__":
    main()
