"""Run from a workflow_dispatch (the run page's relay or the Actions tab). Inputs arrive as environment
variables, never interpolated into a shell, so a note with quotes cannot run anything."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
url, run_id = os.environ.get("IN_URL", ""), os.environ.get("IN_RUN_ID", "")
if not re.match(r"^https://sherpa\.pocketfm\.com/academy/[a-z0-9-]+/[a-z0-9-]+/?$", url):
    sys.exit("not a Sherpa academy article URL")
if run_id and not re.match(r"^[a-z0-9_]+$", run_id):
    sys.exit("bad run id")
if os.environ.get("IN_APPROVE"):
    from agent.orchestrator import approve
    for a in json.loads(os.environ["IN_APPROVE"]):
        approve(run_id, str(a["gate"]), bool(a.get("approved", True)), str(a.get("note", ""))[:1000], str(a.get("by", "reviewer"))[:80],
                back_to=str(a.get("back_to", ""))[:20])
env = dict(os.environ, APPROVALS=os.environ.get("IN_APPROVALS") or "required")
args = [sys.executable, "-m", "agent", "run", url, "--stack", os.environ.get("IN_STACK") or "premium"]
if run_id: args += ["--run-id", run_id]
if os.environ.get("IN_UNTIL"): args += ["--until", os.environ["IN_UNTIL"]]
sys.exit(subprocess.call(args, env=env))
