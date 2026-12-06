"""A real run that exercises a send-back from start to finish. Used by the "Smoke test" workflow.

It runs one article with real models, approves the script (and the figures, on a money article), sends the
final cut back to a chosen step with a note, and checks that only that step and the ones after it ran again.
Costs about $1 to $4 and 45 minutes (estimate). Its run folder is uploaded as an artifact and never committed.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.core import ROOT  # noqa: E402
from agent.orchestrator import approve, run  # noqa: E402

url = os.environ.get("SMOKE_URL") or "https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers"
back_to = os.environ.get("SMOKE_BACK_TO") or "09_voice"
note = os.environ.get("SMOKE_NOTE") or "Sherpa = SHER-pah"
rid = "smoke_" + time.strftime("%Y%m%d_%H%M%S")
rd = ROOT / "runs" / rid


def status():
    return json.loads((rd / "status.json").read_text())


def events():
    return [json.loads(l) for l in (rd / "events.jsonl").read_text().splitlines() if l.strip()]


def fail(msg):
    print(f"SMOKE TEST FAILED: {msg}")
    sys.exit(1)


run(url, run_id=rid)
for _ in range(3):                       # approve every gate before the final cut
    st = status()
    if st["status"] != "awaiting_approval":
        fail(f"expected a pause for approval, got {st['status']}: {st.get('reason')}")
    if st["reason"] == "final_cut":
        break
    approve(rid, st["reason"], True, by="smoke test")
    run(url, run_id=rid)
else:
    fail("never reached the final cut")

approve(rid, "final_cut", False, note=note, by="smoke test", back_to=back_to)
before = len(events())
run(url, run_id=rid)
last = events()[before:]
starts = [e["stage"] for e in last if e["type"] == "stage_start"]
rewinds = [e for e in last if e["type"] == "rewind"]
if not rewinds or (rewinds[0].get("detail") or {}).get("to") != back_to:
    fail(f"the rejection did not return to {back_to}: {[r['say'] for r in rewinds]}")
if not starts or starts[0] != back_to:
    fail(f"the first step to run again was {starts[:1]}, expected {back_to}")
if status().get("reason") != "final_cut":
    fail(f"expected the new cut to wait for approval, got {status()}")
print(f"SMOKE TEST PASSED: sent back to {back_to}; steps run again: {', '.join(starts)}. Run folder: runs/{rid}")
