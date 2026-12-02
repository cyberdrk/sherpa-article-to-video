"""Fill the README results table from the sample scorecards."""
import json, re
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
rows = ["| Module | Article | Format | Runtime | First step | Chapters | Repairs | Cost | Watch |", "|---|---|---|---|---|---|---|---|---|"]
mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}" if x is not None else "n/a"
for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text()):
    pk = ROOT / "runs" / (s.get("run") or "-") / "package"
    if not (pk / "scorecard.json").exists():
        rows.append(f"| {s['module']} | {s['url'].split('/')[-1]} | running | | | | | | |"); continue
    c = json.loads((pk / "scorecard.json").read_text())
    rows.append(f"| {s['module']} | [{s['url'].split('/')[-1].replace('-', ' ')}]({s['url']}) | {c['format'].replace('_', ' ')} | {mm(c.get('runtime_s'))} | "
                f"{mm(c.get('first_step_s'))} | {c.get('chapters')} | {c.get('repairs', 0)} | ${c.get('cost_usd', 0):.2f} | "
                f"[video](runs/{s['run']}/package/video.mp4) · [screenplay](runs/{s['run']}/package/screenplay.md) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run={s['run']}) |")
r = (ROOT / "README.md").read_text()
r = re.sub(r"<!-- RESULTS -->.*?<!-- /RESULTS -->", "<!-- RESULTS -->\n" + "\n".join(rows) + "\n<!-- /RESULTS -->", r, flags=re.S)
(ROOT / "README.md").write_text(r)
print("README table:", len(rows) - 2, "rows")
