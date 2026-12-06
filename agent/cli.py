"""python -m agent run <url> [--until 08_storyboard] [--stack lean] [--mode handoff] [--run-id ID]
python -m agent approve <run_id> <gate> [--reject "note"]"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path


def main(argv=None):
    p = argparse.ArgumentParser(prog="agent")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the pipeline on one Sherpa academy article URL")
    r.add_argument("url")
    r.add_argument("--until", default=None, help="stop after this stage, e.g. 08_storyboard")
    r.add_argument("--stack", default=None, choices=["premium", "lean"])
    r.add_argument("--mode", default=None, choices=["api", "handoff"])
    r.add_argument("--run-id", default=None)
    ap = sub.add_parser("approve", help="approve (or send back) a run waiting at a human approval step")
    ap.add_argument("run_id")
    ap.add_argument("gate")
    ap.add_argument("--reject", default=None, metavar="NOTE", help="send it back with this note")
    ap.add_argument("--by", default="reviewer")
    ap.add_argument("--back-to", default="", help="when sending back: the step to return to, such as 09_voice")
    a = p.parse_args(argv)
    if a.cmd == "approve":
        from .orchestrator import approve
        f = approve(a.run_id, a.gate, approved=a.reject is None, note=a.reject or "", by=a.by, back_to=a.back_to)
        print(f"Recorded at {f}. Resume with: python -m agent run <url> --run-id {a.run_id}")
        return 0
    if a.cmd == "run":
        from .orchestrator import run
        ctx = run(a.url, until=a.until, stack=a.stack, model_mode=a.mode, run_id=a.run_id)
        status = json.loads((ctx.run_dir / "status.json").read_text())
        print(json.dumps(status, indent=2))
        return 0 if status["status"] == "done" else 2


if __name__ == "__main__":
    sys.exit(main())
