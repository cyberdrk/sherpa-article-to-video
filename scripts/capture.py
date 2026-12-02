"""Capture article snapshots and public Sherpa screens with the live fetcher (run on GitHub's machines).
  python scripts/capture.py data/capture_list.txt
"""
import importlib, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
fetch = importlib.import_module("agent.01_fetch.run")
cap = importlib.import_module("agent.08b_capture.run")
from agent.core import slug_from_url, sha

urls = [u.strip() for u in Path(sys.argv[1]).read_text().splitlines() if u.strip() and not u.startswith("#")]
report = []
for u in urls:
    try:
        data = fetch.fetch_playwright(u)
        data["url"], data["hash"] = u, sha(data["html"] + json.dumps(data["panels"]), 16)
        from datetime import datetime, timezone
        data["fetched_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        fetch.save_snapshot(slug_from_url(u), data)
        report.append({"url": u, "tabs": data["tab_count"], "panels": len(data["panels"]), "chars": len(data["html"])})
    except Exception as e:
        report.append({"url": u, "error": f"{type(e).__name__}: {e}"[:300]})
for page in cap.PAGES:
    ok = cap.capture(page, Path(f"/tmp/{page}.png"))
    report.append({"screen": page, "ok": ok})
print(json.dumps(report, indent=1))
Path("data/capture_report.json").write_text(json.dumps(report, indent=1))
