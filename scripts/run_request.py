"""Run a request file pushed to requests/ (how runs start when no API token is at hand).
{"url": ..., "stack": "premium", "run_id": "...", "until": null, "mode": "api",
 "approvals": "required" | "auto",
 "approve": [{"gate": "script_and_storyboard", "approved": true, "note": "...", "by": "dipti (delegated)"}]}
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
r = json.load(open(sys.argv[1]))
if r.get("approve"):
    from agent.orchestrator import approve
    for a in r["approve"]:
        approve(r["run_id"], a["gate"], approved=a.get("approved", True), note=a.get("note", ""), by=a.get("by", "reviewer"))
env = dict(os.environ)
if r.get("approvals"):
    env["APPROVALS"] = r["approvals"]
args = [sys.executable, "-m", "agent", "run", r["url"], "--stack", r.get("stack", "premium")]
for k, flag in (("run_id", "--run-id"), ("until", "--until"), ("mode", "--mode")):
    if r.get(k):
        args += [flag, r[k]]
sys.exit(subprocess.call(args, env=env))
