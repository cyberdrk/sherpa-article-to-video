"""Fill the README results table from the sample scorecards."""
import json, re
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cyberdrk.github.io/sherpa-article-to-video"
rows = ["| Module | Video (links to the article) | Format | Runtime | First step | Chapters | Rewrite rounds | Voice | Spent, all attempts | Watch |", "|---|---|---|---|---|---|---|---|---|---|"]
VOICE = {"elevenlabs": "ElevenLabs", "kokoro": "Kokoro (free)"}


def logged(run):
    """Spend across every logged attempt, and rewrite rounds, from the run's event log."""
    f = ROOT / "runs" / run / "events.jsonl"
    evs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    tot = sum(e.get("cost_usd") or 0.0 for e in evs)
    c = ROOT / "runs" / run / "cost.json"
    if c.exists():
        tot += sum(x.get("usd", 0) for x in json.loads(c.read_text()) if x.get("stage") == "09_voice")
    return tot, sum(1 for e in evs if e["type"] == "repair" and e["stage"] == "06_screenplay")
mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}" if x is not None else "n/a"
for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text()):
    pk = ROOT / "runs" / (s.get("run") or "-") / "package"
    if not (pk / "scorecard.json").exists():
        rows.append(f"| {s['module']} | {s['url'].split('/')[-1]} | running | | | | | | | |"); continue
    c = json.loads((pk / "scorecard.json").read_text())
    spent, rw = logged(s["run"])
    title = json.loads((pk / "screenplay.json").read_text()).get("title") or s['url'].split('/')[-1].replace('-', ' ')
    eng = c.get('voice', {}).get('engine', '')
    rows.append(f"| {s['module']} | [{title}]({s['url']}) | {c['format'].replace('_', ' ')} | {mm(c.get('runtime_s'))} | "
                f"{mm(c.get('first_step_s'))} | {c.get('chapters')} | {rw} | {VOICE.get(eng, eng)} | ${spent:.2f} | "
                f"[video]({SITE}/runs/{s['run']}/package/video.mp4) · [screenplay](runs/{s['run']}/package/screenplay.md) · "
                f"[storyboard]({SITE}/runs/{s['run']}/package/storyboard.html) · [run]({SITE}/track.html?run={s['run']}) · "
                f"[report card]({SITE}/report.html#{s['run']}) |")
r = (ROOT / "README.md").read_text()
r = re.sub(r"<!-- RESULTS -->.*?<!-- /RESULTS -->", "<!-- RESULTS -->\n" + "\n".join(rows) + "\n<!-- /RESULTS -->", r, flags=re.S)
(ROOT / "README.md").write_text(r)
print("README table:", len(rows) - 2, "rows")
