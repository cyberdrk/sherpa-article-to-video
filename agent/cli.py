"""python -m agent run <url> [--until 08_storyboard] [--stack lean] [--mode handoff]"""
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
    a = p.parse_args(argv)
    if a.cmd == "run":
        from .orchestrator import run
        ctx = run(a.url, until=a.until, stack=a.stack, model_mode=a.mode, run_id=a.run_id)
        status = json.loads((ctx.run_dir / "status.json").read_text())
        print(json.dumps(status, indent=2))
        return 0 if status["status"] == "done" else 2


if __name__ == "__main__":
    sys.exit(main())
