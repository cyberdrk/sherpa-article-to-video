"""Check the README and the note against the writing rules.
Answer, then context, then what I did, then how it worked. Bold-led bullets. Sentences of 20 words or fewer. No em dashes."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORDER = ["Summary", "Context", "Next steps"]   # the note answers first and ends with what happens next
HYPE = ["revolutionary", "game-changing", "cutting-edge", "seamless", "world-class", "unparalleled", "best-in-class",
        "incredible", "amazing", "groundbreaking", "state-of-the-art", "supercharge", "effortless"]


def prose(text):
    out, fence = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
            continue
        if fence or line.startswith("|") or line.startswith("#") or line.startswith("<!--") or line.startswith("!["):
            continue
        if " · " in line and "." not in re.sub(r"\([^)]*\)", "", line):   # a row of links, not prose
            continue
        out.append(line)
    return out


def check(path):
    text = (ROOT / path).read_text()
    errs = []
    heads = re.findall(r"^## (.+)$", text, re.M)
    if [h for h in heads if h in ORDER] != ORDER:
        errs.append(f"top headings out of order: {heads}")
    lines = prose(text)
    for line in lines:
        s = line.strip()
        if re.match(r"^(- |\d+\. )", s) and not re.match(r"^(- |\d+\. )\*\*", s):
            errs.append(f"bullet without a bold lead: {s[:70]}")
    body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", "\n".join(lines))
    body = re.sub(r"\*\*|`|\*", "", body)
    for sent in re.split(r"(?<=[.!?])\s+|\n", body):
        if len(sent.split()) > 20:
            errs.append(f"sentence over 20 words: {sent.strip()[:80]}")
    if "—" in text:
        errs.append("em dash")
    for w in HYPE:
        if re.search(r"\b" + w + r"\b", text, re.I):
            errs.append(f"hype word: {w}")
    return errs


# Informal or odd phrases that must not come back into the site, README or note.
BANNED = ["stepsister", "build partner", "hiring team", "claude, accepted", "ran dry", "earned its keep", "earned their place",
          "my own bug", "delegated reviewer", "yaar", "parallel chats"]


def check_site():
    errs = []
    files = [ROOT / "README.md", ROOT / "NOTE.md"] + sorted((ROOT / "web").glob("*.html")) + sorted((ROOT / "web").glob("*.js")) + sorted((ROOT / "web").glob("*.json"))
    for f in files:
        text = f.read_text(errors="ignore")
        low = text.lower()
        for w in BANNED:
            if w in low:
                errs.append(f"{f.relative_to(ROOT)}: banned phrase '{w}'")
        if f.suffix in (".html", ".js", ".json") and "\u2014" in text:
            errs.append(f"{f.relative_to(ROOT)}: em dash")
        for w in HYPE:
            if re.search(r"\b" + w + r"\b", text, re.I):
                errs.append(f"{f.relative_to(ROOT)}: hype word '{w}'")
    return errs


bad = 0
site = check_site()
print(f"site text: {'pass' if not site else 'FAIL'}")
for x in site:
    print("  -", x)
bad += len(site)
for p in sys.argv[1:] or ["README.md", "NOTE.md"]:
    e = check(p)
    print(f"{p}: {'pass' if not e else 'FAIL'}")
    for x in e:
        print("  -", x)
    bad += len(e)
sys.exit(1 if bad else 0)
