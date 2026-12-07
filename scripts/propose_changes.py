"""Turn people's feedback and the report cards into proposed changes, then let code decide what may happen.

python scripts/propose_changes.py              digest only: reports/feedback_digest.json (free, reads files)
python scripts/propose_changes.py --propose    plus one model call that proposes changes (needs ANTHROPIC_API_KEY)
python scripts/propose_changes.py --propose --apply
                                               plus: word fixes written to config/pronunciations.yaml, and rule or
                                               prompt changes written to the working tree for a pull request

What code allows, whatever the model proposes:
- word fixes are applied, because they are two-way doors and change one word;
- rule and prompt changes for every video go to a pull request, and the regression gate runs before the owner merges;
- notes about one article are dropped, because they mean nothing for other articles;
- anything touching the agent's code, the tests, the checks or the truth, approval, recovery or budget settings is
  refused. A model never loosens its own checks.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ALLOWED_FILES = {"config/brief.yaml", "config/pronunciations.yaml", "config/style_bible.yaml", "config/canonical_terms.yaml"}
ALLOWED_PREFIX = ("prompts/",)
REFUSED_KEYS = ("truth", "approvals", "recovery", "budget")      # top-level sections of brief.yaml a model may not touch
SEND_BACK = re.compile(r"^The reviewer sent it back: (.*?)(?:\. Going back to (\S+?)\.?)?$", re.S)


def _json(p) -> dict | list:
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else {}


def digest() -> dict:
    """Everything people and checks have said, counted. No model involved."""
    send_backs, fail_rules, by_step = [], collections.Counter(), collections.Counter()
    for f in sorted(glob.glob(str(ROOT / "runs" / "*" / "events.jsonl"))):
        run = Path(f).parent.name
        if run.startswith(("gate_", "smoke_", "ci_")):
            continue
        for line in Path(f).read_text().splitlines():
            e = json.loads(line)
            if e["type"] == "check_fail":
                fail_rules[(e.get("detail") or {}).get("rule") or "other"] += 1
            if e["type"] == "rewind":
                m = SEND_BACK.match(e["say"])
                if m:
                    to = (e.get("detail") or {}).get("to") or m.group(2) or "06_screenplay"
                    send_backs.append({"run": run, "to": to, "note": m.group(1)[:1200]})
                    by_step[to] += 1
    word_fixes = {}
    for f in sorted(glob.glob(str(ROOT / "runs" / "*" / "fixes.json"))):
        for kind, fixes in _json(f).items():
            for x in fixes:
                word_fixes.setdefault((kind, x["from"].lower()), {"kind": kind, "from": x["from"], "to": x["to"], "runs": []})["runs"].append(Path(f).parent.name)
    cards = (_json(ROOT / "reports" / "report_cards.json") or []) + (_json(ROOT / "reports" / "live_report_cards.json") or [])
    rows = collections.defaultdict(lambda: {"Fail": 0, "Partial": 0, "videos": 0})
    for c in cards:
        for sec in c.get("sections", {}).values():
            for r in sec:
                rows[r["name"]]["videos"] += 1
                if r["status"] in ("Fail", "Partial"):
                    rows[r["name"]][r["status"]] += 1
    weak = sorted(([k, v] for k, v in rows.items() if v["Fail"] + v["Partial"]), key=lambda kv: -(2 * kv[1]["Fail"] + kv[1]["Partial"]))
    rules = yaml.safe_load((ROOT / "config" / "brief.yaml").read_text())
    conflicts = [s for s in send_backs if re.search(r"\brecap", s["note"], re.I) and
                 (rules.get("structure") or {}).get("chapter_recap_line", {}).get("value")]
    return {"send_backs": send_backs, "send_backs_by_step": dict(by_step), "word_fixes": list(word_fixes.values()),
            "failed_checks": dict(fail_rules.most_common()), "weak_report_rows": weak[:15],
            "conflicts_with_rules": [{"run": s["run"], "rule": "structure.chapter_recap_line",
                                      "note": s["note"][:300]} for s in conflicts],
            "videos": len(cards)}


PROPOSER = """You improve a pipeline that turns articles into short teaching videos. You are given a digest of what
people sent back, which checks failed and which report card rows fail across videos. Propose at most 6 changes.
Reply with JSON only: {"proposals": [{"kind": "word_fix|rule_change|prompt_change|article_note",
"title": "...", "evidence": "counts from the digest", "file": "path", "find": "exact text to replace, or empty for word_fix",
"replace": "new text", "word": "for word_fix", "say": "for word_fix", "scope": "this_article|every_video",
"door": "one_way|two_way", "expected": "what changes in the next run"}]}
Rules: propose a change only when the digest shows it more than once, or a person asked for it. Never loosen a check,
an approval, a limit or a budget. A note about one article is kind article_note. Prefer the smallest change."""


def propose(d: dict) -> list[dict]:
    from agent.llm import _call_anthropic, _parse
    text, _ = _call_anthropic(PROPOSER, json.dumps(d)[:60000], 4000)
    return (_parse(text, True) or {}).get("proposals", [])


def validate(p: dict) -> tuple[str, str]:
    """Return (verdict, reason). verdict is apply, pull_request, drop or refuse."""
    kind, f = p.get("kind"), (p.get("file") or "").strip()
    if kind == "article_note" or p.get("scope") == "this_article":
        return "drop", "about one article; it means nothing for other articles"
    if kind == "word_fix":
        if p.get("word") and p.get("say") and len(p["word"].split()) <= 4 and len(p["say"].split()) <= 6:
            return "apply", "a word fix changes one word and is easy to undo"
        return "refuse", "a word fix needs a short word and a short replacement"
    if f not in ALLOWED_FILES and not f.startswith(ALLOWED_PREFIX):
        return "refuse", f"{f or 'no file'} is outside the files a proposal may change"
    if f == "config/brief.yaml":
        section = _section_of(p.get("find", ""))
        if section in REFUSED_KEYS:
            return "refuse", f"the {section} settings are never changed by a model"
    if not p.get("find") or not p.get("replace"):
        return "refuse", "a change needs the exact text to replace and the new text"
    if not (ROOT / f).exists() or p["find"] not in (ROOT / f).read_text():
        return "refuse", "the text to replace is not in the file"
    return "pull_request", "changes every video, so the regression gate runs and the owner decides"


def _section_of(snippet: str) -> str:
    """Which top-level section of brief.yaml holds this text."""
    text = (ROOT / "config" / "brief.yaml").read_text()
    i = text.find(snippet) if snippet else -1
    if i < 0:
        return ""
    heads = [m for m in re.finditer(r"^([a-z_]+):", text[:i], re.M)]
    return heads[-1].group(1) if heads else ""


def apply(p: dict, verdict: str) -> None:
    if verdict == "apply":
        path = ROOT / "config" / "pronunciations.yaml"
        words = yaml.safe_load(path.read_text()) or {}
        if p["word"].lower() not in {k.lower() for k in words}:
            with path.open("a", encoding="utf-8") as fh:
                fh.write(f'{p["word"]}: "{p["say"]}"\n')
    elif verdict == "pull_request":
        f = ROOT / p["file"]
        f.write_text(f.read_text().replace(p["find"], p["replace"], 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--propose", action="store_true")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    d = digest()
    (ROOT / "reports" / "feedback_digest.json").write_text(json.dumps(d, indent=1))
    print(f"Digest: {len(d['send_backs'])} send-backs, {len(d['word_fixes'])} word fixes, "
          f"{sum(d['failed_checks'].values())} failed checks, {len(d['weak_report_rows'])} weak report rows, "
          f"{len(d['conflicts_with_rules'])} notes that conflict with a rule.")
    if not a.propose:
        return 0
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No ANTHROPIC_API_KEY, so no proposals. The digest is written.")
        return 0
    props = [dict(p) for p in propose(d)]
    for x in d["word_fixes"]:                       # a person's word fix needs no model to become permanent
        if x["kind"] == "voice":
            props.append({"kind": "word_fix", "title": f"Say {x['from']} as {x['to']}", "word": x["from"], "say": x["to"],
                          "evidence": f"fixed by a person in {len(x['runs'])} run(s)", "scope": "every_video", "door": "two_way"})
    out = []
    for p in props:
        verdict, why = validate(p)
        if a.apply and verdict in ("apply", "pull_request"):
            apply(p, verdict)
        out.append({**p, "verdict": verdict, "why": why})
        print(f"[{verdict}] {p.get('title', '')}: {why}")
    (ROOT / "reports" / "proposals.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
