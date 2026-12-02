"""Handoff helper: list pending model requests for a run, or save an answer.
  python scripts/handoff.py list <run_id>
  python scripts/handoff.py answer <run_id> <stage-substring> <answer.json>
"""
import json, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "runs"


def pending(run):
    d = root / run / "handoff"
    for req in sorted(d.glob("*.request.json")):
        if not req.with_name(req.name.replace(".request", ".response")).exists():
            yield req, json.loads(req.read_text())


if __name__ == "__main__":
    cmd, run = sys.argv[1], sys.argv[2]
    if cmd == "list":
        for req, r in pending(run):
            print(req.name.split(".")[0], r["stage"], r["role"], r["provider"])
    elif cmd == "answer":
        sub, src = sys.argv[3], Path(sys.argv[4])
        for req, r in pending(run):
            if sub in r["stage"] or sub in r["role"]:
                out = req.with_name(req.name.replace(".request", ".response"))
                json.loads(src.read_text())          # must be valid JSON
                out.write_text(src.read_text())
                print("answered", out.name, r["role"])
                break
        else:
            sys.exit("no pending request matches")
