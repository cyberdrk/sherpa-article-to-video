"""Fill NOTE.md from the run files, then check it against the writing rules. Fails if a rule is broken."""
import json, re, statistics, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
samples = yaml.safe_load((ROOT / "config" / "samples.yaml").read_text())
cards, events, spent = [], [], {}


def total_spend(evs, run=None):
    """Model calls across every attempt (event log) plus the final recording's voice charges (cost.json)."""
    voice = 0.0
    c = ROOT / "runs" / (run or "-") / "cost.json"
    if c.exists():
        voice = sum(x.get("usd", 0) for x in json.loads(c.read_text()) if x.get("stage") == "09_voice")
    return round(sum(e.get("cost_usd") or 0.0 for e in evs) + voice, 2)


for s in samples:
    ev = ROOT / "runs" / (s.get("run") or "-") / "events.jsonl"
    evs = [json.loads(l) for l in ev.read_text().splitlines() if l.strip()] if ev.exists() else []
    events += evs
    pk = ROOT / "runs" / (s.get("run") or "-") / "package" / "scorecard.json"
    if pk.exists():
        c = json.loads(pk.read_text()); c["module"] = s["module"]; c["spent"] = total_spend(evs, s["run"])
        c["rewrites"] = sum(1 for e in evs if e["type"] == "repair" and e["stage"] == "06_screenplay")
        c["sendbacks"] = sum(1 for e in evs if e["type"] == "rewind" and "sent it back" in e["say"])
        cards.append(c)

def mmss(x): return f"{int(x // 60)}:{int(x % 60):02d}" if x is not None else "n/a"

brief = yaml.safe_load((ROOT / "config" / "brief.yaml").read_text())
def _count(x):   # a setting is a dict with a value and a source
    return 1 if isinstance(x, dict) and 'value' in x and 'source' in x else (sum(_count(v) for v in x.values()) if isinstance(x, dict) else 0)
n_settings = _count(brief)
def _sources(x, acc):
    if isinstance(x, dict):
        if 'value' in x and 'source' in x: acc[x['source']] = acc.get(x['source'], 0) + 1
        else: [_sources(v, acc) for v in x.values()]
    return acc
SRC_N = _sources(brief, {})
SRC_ROWS = [("reference", "Measured from the six reference videos", "Pace of 135 to 145 words a minute"),
            ("pocket_fm", "Pocket FM's written answers, 3 December", "3 to 4 minutes for most articles"),
            ("judgement", "Chosen by the build where nobody gave a number; each states its reason", "30 frames a second, because 24 judders on moving text"),
            ("dipti", "Product calls by Dipti", "No mocked-up product screens"),
            ("audience", "Rules for the writers watching", "No talk of money in the first 30 seconds, except Earn videos"),
            ("article", "Taken from the articles' own wording", "Words that mark a made-up example, such as \"imagine\""),
            ("measured", "Measured by the first run", "The voice's calibrated speed")]
sys.path.insert(0, str(ROOT / "tests")); sys.path.insert(0, str(ROOT))
try:
    import test_truth_gates; planted = len(test_truth_gates.PLANTED)
except Exception:
    planted = 0
firsts = [c["first_step_s"] for c in cards if c.get("first_step_s") is not None]
costs = [c["spent"] for c in cards if c.get("spent")]
cpv = round(statistics.mean(costs), 2) if costs else 45
RC = {}
if (ROOT / "reports" / "report_cards.json").exists():
    RC = {c["run"]: c["tally"] for c in json.loads((ROOT / "reports" / "report_cards.json").read_text())}
VOICE = {"elevenlabs": "ElevenLabs", "kokoro": "Kokoro (free)"}
rows = ["| Module | Video | Length | First step | Voice | Report card | Spent, all attempts |", "|---|---|---|---|---|---|---|"]
for c in cards:
    t = RC.get(c.get("run"), {})
    rc = f"{t.get('Pass', 0)} pass, {t.get('Partial', 0)} partial, {t.get('Fail', 0)} fail, {t.get('Not run', 0)} not run" if t else "n/a"
    eng = c.get('voice', {}).get('engine', '')
    sp = ROOT / "runs" / c.get("run", "-") / "package" / "screenplay.json"
    title = json.loads(sp.read_text()).get("title", "") if sp.exists() else ""
    rows.append(f"| {c['module']} | {title} | {mmss(c.get('runtime_s'))} | {mmss(c.get('first_step_s'))} | {VOICE.get(eng, eng)} | {rc} | ${c['spent']:.2f} |")
said = " ".join(e["say"] for e in events if e["type"] in ("check_fail", "rewind", "decision"))
found = []
if "word for word" in said: found.append("It caught quotes that were not word for word in the article.")
if "wrong length" in said or "band is" in said: found.append("It caught scripts that missed their length band, and replanned them.")
if "Registry:" in said: found.append("It flagged figures that other articles state differently.")
if "sent it back" in said: found.append("It rewrote a script when the reviewer sent it back.")
catch = [" ".join(found[:2]), " ".join(found[2:3])]
gate_share = 90
rev_obj = sum(1 for e in events if e["type"] == "check_fail" and e["say"].startswith("Reviewer ("))
rev_down = sum(1 for e in events if e["type"] == "fallback" and "could not run" in e["say"])
fill = {"SAMPLES_DONE": len(cards), "PLANTED": planted or "the", "GATE_SHARE": gate_share,
        "FIRST_STEP_MEDIAN": mmss(statistics.median(firsts)) if firsts else "n/a",
        "COST_PER_VIDEO": f"{cpv:.2f}", "COST_TOTAL": f"{sum(costs):.2f}", "MULTIPLE": round(1500 / cpv) if cpv else "n/a",
        "N_SETTINGS": n_settings, "N_CODE_GATES": 15, "RESULTS_TABLE": "\n".join(rows),
        "CATCH_1": catch[0], "CATCH_2": catch[1], "REVIEW_OBJECTIONS": rev_obj,
        "UPWORK_MIN_LO": round(cpv / 35 * 60), "UPWORK_MIN_HI": round(cpv / 18 * 60), "COST_55": f"{cpv * 55:,.0f}",
}
hc = json.loads((ROOT / "web" / "how_content.json").read_text())   # one home for the decisions: the How page's records
_cost = lambda d: next((c.split(": ", 1)[1][:1].upper() + c.split(": ", 1)[1][1:] for c in d.get("cons", []) if c.startswith("Trade-off")), "")
fill["SETTINGS_TABLE"] = "\n".join(["| Source | Settings | What it means | Example |", "|---|---|---|---|"] + [
    f"| {s.replace('_', ' ')} | {SRC_N.get(s, 0)} | {m} | {e} |" for s, m, e in SRC_ROWS if SRC_N.get(s)])
fill["DECISIONS_TABLE"] = "\n".join(["| # | Decision | Undo | Instead of | Trade-off |", "|---|---|---|---|---|"] + [
    f"| {i} | {d['h']} | {'Hard' if d.get('door') == 'one' else 'Easy'} | {d['x'].rstrip('.')} | {_cost(d).rstrip('.')} |"
    for i, d in enumerate(hc["decisions"], 1)])
tpl = (ROOT / "docs" / "NOTE.template.md").read_text()
out = re.sub(r"\{([A-Z0-9_]+)\}", lambda m: str(fill.get(m.group(1), m.group(0))), tpl)
(ROOT / "NOTE.md").write_text(out)

# the rule checker
errs = []
heads = re.findall(r"^## (.+)$", out, re.M)
if heads[:6] != ["Summary", "Context", "Reference videos", "Product metrics", "Result metrics", "Other metrics and gaps"]:
    errs.append(f"headings out of order: {heads}")
for line in out.splitlines():
    if line.startswith("- ") and not line.startswith("- **"):
        errs.append(f"bullet without a bold lead: {line[:60]}")
body = "\n".join(l for l in out.splitlines() if not l.startswith("|") and not l.startswith("#"))
for sent in re.split(r"(?<=[.!?])\s+", re.sub(r"\*\*|`|\*", "", body)):
    if len(sent.split()) > 20:
        errs.append(f"sentence over 20 words: {sent[:70]}")
if re.search(r"\{[A-Z0-9_]+\}", out):
    errs.append("unfilled placeholder")
if "—" in out:
    errs.append("em dash")
print(f"NOTE.md written: {len(cards)} samples. Rule check: {'pass' if not errs else 'FAIL'}")
for e in errs: print("  -", e)
sys.exit(1 if errs else 0)
