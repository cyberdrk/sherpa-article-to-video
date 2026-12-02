"""Deterministic checks: plain comparisons that give the same answer every time.

Each check takes (screenplay, ir, ctx_brief, route) and returns a list of problems:
{"rule", "scene", "say", ...}. An empty list means pass.
"""
from __future__ import annotations
import re
import statistics

from rapidfuzz import fuzz

SPELLED = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
           "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
           "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
           "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000,
           "million": 1_000_000, "half": 0.5}
NUM = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
_N = r"(?:#?\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
LABEL = re.compile(r"\b(step|chapter|part|ending|type|tip|scene|episode|ep\.?|number|no\.)\s*" + _N + r"(?:\s+of\s+" + _N + r")?\b", re.I)
QUOTE = re.compile(r"[\"“”]([^\"“”]{3,})[\"“”]")
SENT = re.compile(r"(?<=[.!?])\s+")
GREETING = re.compile(r"^\s*(hello|hi|hey|welcome|greetings)\b", re.I)
DATED = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b|\bdays left\b|\bdeadline\b|\bprize pool\b", re.I)
RANGE = re.compile(r"(\d[\d,]*)\s*(?:to|-|–)\s*(\d[\d,]*)")
DISCLAIMER_WORDS = ("your contract", "indicative", "may change", "check your contract")


def norm(t: str) -> str:
    t = (t or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...")
    return re.sub(r"\s+", " ", t).strip().lower()


def numbers_in(text: str) -> set[str]:
    text = LABEL.sub(" ", text or "")
    found = {n.replace(",", "").replace("$", "").rstrip("%") for n in NUM.findall(text)}
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in SPELLED:
            v = SPELLED[w]
            found.add(str(int(v)) if v >= 1 else str(v))
    return {f for f in found if f}


def block_text(ir, ids):
    by = {b["id"]: b for b in ir["blocks"]}
    return " ".join(by[i]["text"] for i in ids if i in by)


def scene_text(s):
    return f"{s.get('vo', '')} {s.get('on_screen', '')}"


def wpm(brief):
    lo, hi = brief["pace"]["wpm"]["value"]
    return (lo + hi) / 2


def scene_seconds(s, brief):
    return len((s.get("vo") or "").split()) / wpm(brief) * 60 + s.get("pad_s", 0.6)


# ---------------------------------------------------------------- the checks
def provenance(sp, ir, brief, route):
    ids = {b["id"] for b in ir["blocks"]}
    out = []
    for s in sp["scenes"]:
        if s.get("role") in ("end", "cta") and not s.get("cites"):
            continue
        if not s.get("cites"):
            out.append({"rule": "provenance", "scene": s["id"], "say": f"Scene {s['id']} cites no article block."})
        elif any(c not in ids for c in s["cites"]):
            bad = [c for c in s["cites"] if c not in ids]
            out.append({"rule": "provenance", "scene": s["id"], "say": f"Scene {s['id']} cites blocks that do not exist: {bad}."})
    return out


def quotes_exact(sp, ir, brief, route):
    out = []
    for s in sp["scenes"]:
        src = norm(block_text(ir, s.get("cites", [])))
        for q in QUOTE.findall(scene_text(s)):
            if norm(q) not in src:
                out.append({"rule": "quote_exact", "scene": s["id"],
                            "say": f"Scene {s['id']} quotes \"{q[:60]}\", which is not word for word in its cited blocks."})
    return out


def numbers_cited(sp, ir, brief, route):
    out = []
    for s in sp["scenes"]:
        src = block_text(ir, s.get("cites", []))
        have = numbers_in(src)
        for n in numbers_in(scene_text(s)) - have:
            out.append({"rule": "number_in_cited_block", "scene": s["id"],
                        "say": f"Scene {s['id']} says {n}, which does not appear in its cited blocks."})
        # a range in the article must not be collapsed to one end
        for a, b in RANGE.findall(src):
            a, b = a.replace(",", ""), b.replace(",", "")
            txt = scene_text(s)
            if a in numbers_in(txt) and b not in numbers_in(txt):
                out.append({"rule": "range_collapsed", "scene": s["id"],
                            "say": f"Scene {s['id']} says {a} where the article says {a} to {b}."})
    return out


def illustrative_framing(sp, ir, brief, route):
    framing = [w.lower() for w in brief["truth"]["illustrative_framing_words"]["value"]]
    by = {b["id"]: b for b in ir["blocks"]}
    out = []
    for s in sp["scenes"]:
        cited = [by[c] for c in s.get("cites", []) if c in by]
        real = set().union(*[numbers_in(b["text"]) for b in cited if not b["flags"].get("illustrative")]) if cited else set()
        made = set().union(*[numbers_in(b["text"]) for b in cited if b["flags"].get("illustrative")]) if cited else set()
        only_made = made - real
        for sent in SENT.split(s.get("vo", "")):
            hit = numbers_in(sent) & only_made
            if hit and not any(f in sent.lower() for f in framing):
                out.append({"rule": "illustrative_framing", "scene": s["id"],
                            "say": f"Scene {s['id']} states {', '.join(sorted(hit))} from a made-up example without saying it is an example."})
    return out


def dated_specifics(sp, ir, brief, route):
    return [{"rule": "dated_specific", "scene": s["id"], "say": f"Scene {s['id']} names a date or deadline that will expire."}
            for s in sp["scenes"] if DATED.search(scene_text(s))]


def disclaimers(sp, ir, brief, route):
    by = {b["id"]: b for b in ir["blocks"]}
    out = []
    for s in sp["scenes"]:
        if any(by[c]["flags"].get("disclaimer") for c in s.get("cites", []) if c in by):
            if not any(w in norm(scene_text(s)) for w in DISCLAIMER_WORDS):
                out.append({"rule": "disclaimer_carried", "scene": s["id"],
                            "say": f"Scene {s['id']} uses a block marked 'indicative' but drops the disclaimer."})
    return out


def redundancy(sp, ir, brief, route):
    out = []
    for s in sp["scenes"]:
        os_, vo = norm(s.get("on_screen", "")), norm(s.get("vo", ""))
        if len(os_.split()) >= 5 and os_.strip(" .") in vo:
            out.append({"rule": "redundancy", "scene": s["id"], "say": f"Scene {s['id']} puts the voiceover on screen word for word."})
    return out


def banned_words(sp, ir, brief, route):
    banned = brief["language"]["banned_words"]["value"]
    out = []
    for s in sp["scenes"]:
        t = norm(scene_text(s))
        for w in banned:
            if re.search(rf"\b{re.escape(w.lower())}\b", t) and not (route.get("money_article") and w in ("revenue share",)):
                out.append({"rule": "banned_word", "scene": s["id"], "say": f"Scene {s['id']} uses the banned word '{w}'."})
    return out


def on_screen_limits(sp, ir, brief, route):
    mw, ml = brief["on_screen"]["max_words"]["value"], brief["on_screen"]["max_lines"]["value"]
    out = []
    for s in sp["scenes"]:
        t = s.get("on_screen", "") or ""
        if len(t.split()) > mw or t.count("\n") + 1 > ml:
            out.append({"rule": "on_screen_limit", "scene": s["id"],
                        "say": f"Scene {s['id']} has {len(t.split())} words on screen; the limit is {mw} words, {ml} lines."})
    return out


def sentence_length(sp, ir, brief, route):
    cap = brief["language"]["sentence_max_words"]["value"]
    out = []
    for s in sp["scenes"]:
        if s.get("role") == "excerpt":
            continue
        for sent in SENT.split(s.get("vo", "")):
            n = len(sent.split())
            if n > cap:
                out.append({"rule": "sentence_length", "scene": s["id"],
                            "say": f"Scene {s['id']} has a {n}-word sentence; the cap is {cap}."})
    return out


def opening(sp, ir, brief, route):
    out = []
    first = sp["scenes"][0]
    if GREETING.search(first.get("vo", "")):
        out.append({"rule": "greeting_opener", "scene": first["id"], "say": "The video opens with a greeting instead of the writer's question."})
    if not route.get("money_article"):
        t, secs = 0.0, 0.0
        for s in sp["scenes"]:
            if secs > 30:
                break
            if re.search(r"\$\d|\bearn|\bmoney\b|\bincome\b|\brevenue\b", s.get("vo", ""), re.I):
                out.append({"rule": "money_in_opening", "scene": s["id"], "say": f"Scene {s['id']} talks about money in the first 30 seconds of a craft video."})
            secs += scene_seconds(s, brief)
    return out


def first_step(sp, ir, brief, route):
    limit_s = brief["structure"]["first_step_by_s"]["value"]
    limit_w = brief["structure"]["words_before_first_step_max"]["value"]
    secs, words = 0.0, 0
    for s in sp["scenes"]:
        if s.get("role") == "step":
            out = []
            if secs > limit_s:
                out.append({"rule": "first_step_time", "scene": s["id"], "say": f"The first step starts at {secs:.0f} s; it must start by {limit_s} s."})
            if words > limit_w:
                out.append({"rule": "first_step_words", "scene": s["id"], "say": f"{words} words come before the first step; the limit is {limit_w}."})
            return out
        secs += scene_seconds(s, brief)
        words += len((s.get("vo") or "").split())
    return [{"rule": "first_step_missing", "scene": sp["scenes"][0]["id"], "say": "No scene is marked as a step."}]


def runtime(sp, ir, brief, route):
    total = sum(scene_seconds(s, brief) for s in sp["scenes"])
    lo, hi = route["runtime_s"]
    tol = brief.get("format", {}).get("runtime_tolerance", {}).get("value", 0.15)
    if total < lo * (1 - tol) or total > hi * (1 + tol):
        return [{"rule": "runtime", "scene": sp["scenes"][-1]["id"],
                 "say": f"Planned runtime is {total:.0f} s; the band is {lo} to {hi} s, give or take {tol:.0%}.", "total_s": round(total)}]
    return []


def chapters(sp, ir, brief, route):
    ch = sp.get("chapters") or []
    if len(ch) < 2:
        return [{"rule": "chapters", "scene": sp["scenes"][0]["id"], "say": "The video needs chapters, one per step."}]
    return []


def sensitive_excerpts(sp, ir, brief, route):
    by = {b["id"]: b for b in ir["blocks"]}
    out = []
    for s in sp["scenes"]:
        for q in QUOTE.findall(s.get("vo", "")):
            for c in s.get("cites", []):
                b = by.get(c)
                if b and b["type"] == "excerpt" and b["flags"].get("sensitive") and norm(q) in norm(b["text"]):
                    out.append({"rule": "sensitive_read_aloud", "scene": s["id"],
                                "say": f"Scene {s['id']} reads a violent or sensitive excerpt aloud; describe it instead."})
    return out


HARD = [provenance, quotes_exact, numbers_cited, illustrative_framing, dated_specifics, disclaimers, redundancy,
        banned_words, on_screen_limits, sentence_length, opening, first_step, runtime, chapters, sensitive_excerpts]


def coverage(sp, ir):
    """Soft score: share of 'In short' points the voiceover carries."""
    items = []
    for b in ir["blocks"]:
        if b["type"] == "summary":
            items += b.get("items") or b["text"].split("\n")
    if not items:
        return None
    vo = norm(" ".join(s.get("vo", "") for s in sp["scenes"]))
    hit = sum(1 for it in items if fuzz.partial_ratio(norm(it), vo) >= 60 or fuzz.token_set_ratio(norm(it), vo) >= 70)
    return round(hit / len(items), 2)


def stats(sp, brief):
    sents = [len(x.split()) for s in sp["scenes"] for x in SENT.split(s.get("vo", "")) if x.strip()]
    total = sum(scene_seconds(s, brief) for s in sp["scenes"])
    words = sum(len((s.get("vo") or "").split()) for s in sp["scenes"])
    return {"planned_runtime_s": round(total), "vo_words": words,
            "mean_sentence_words": round(statistics.mean(sents), 1) if sents else 0,
            "scenes": len(sp["scenes"]), "chapters": len(sp.get("chapters") or [])}


def run_all(sp, ir, brief, route):
    problems = []
    for chk in HARD:
        problems += chk(sp, ir, brief, route)
    return problems
