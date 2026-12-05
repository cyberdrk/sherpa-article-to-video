"""Stage 02, structure. Owner: code, because block ids must never change between runs or citations break.

Turns the article into numbered, typed blocks (b01, b02...) with a fingerprint each.
Types: title, subtitle, summary, heading, paragraph, list, excerpt, step, table, image, cta.
Flags: illustrative (made-up example), disclaimer, money, dated, sensitive.
"""
from __future__ import annotations
import re

from bs4 import BeautifulSoup, NavigableString, Tag

from ..core import StageFailed, sha

START = "Splitting the article into numbered blocks the script can cite."
STOP_TEXT = "Was this article helpful"
ILLUSTRATIVE = re.compile(r"\bmade[- ]up\b|\billustrative\b|\bquick example\b|\bmight look like\b|\bnot real\b|\bsample (application|episode|feedback|idea)\b|\bfor illustration\b", re.I)
DISCLAIMER = re.compile(r"\bindicative\b|contract (governs|wins|is what counts)|\bmay change\b|\bsubject to change\b|\bterms in your contract\b", re.I)
MONEY = re.compile(r"\$\s?\d|\bUSD\b|\bper cent\b|\d\s?%|\bbonus(es)?\b|\bpay(out|ment|s)?\b|\bpaid\b|\brevenue\b|\bearn(ings|ed)?\b|\bcoins?\b", re.I)
DATED = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b|\b\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b|\bdays left\b|\bprize pool\b|\bdeadline\b", re.I)
SENSITIVE = re.compile(r"\b(kill(ed|ing|s)?|blood(y)?|stab(bed|bing)?|murder(ed|er)?|corpse|choke(d)?|chok(ing)|rape(d)?|assault(ed)?|drugg(ed|ing)|naked|nude|torture(d)?|bit(e|ing|ten) (her|his) neck|slap(ped)?|whip(ped|ping)?|abduct(ed|ion)?|suicide)\b", re.I)


def clean(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip()


def flags_for(text: str) -> dict:
    return {k: bool(rx.search(text)) for k, rx in
            (("illustrative", ILLUSTRATIVE), ("disclaimer", DISCLAIMER), ("money", MONEY),
             ("dated", DATED), ("sensitive", SENSITIVE)) if rx.search(text)}


def parse(raw: dict) -> dict:
    soup = BeautifulSoup(raw["html"], "lxml")
    root = soup.find("article") or soup
    blocks, meta = [], {"title": "", "subtitle": "", "read_min": None, "topic": None}
    stopped = False
    consumed = set()
    section = ""
    illustrative_section = False

    def add(type_, text, **extra):
        text = clean(text) if type_ not in ("excerpt", "table", "list") else text.strip()
        if not text:
            return
        f = flags_for(text)
        if illustrative_section and type_ in ("paragraph", "list", "table", "excerpt"):
            f["illustrative"] = True
        blocks.append({"type": type_, "text": text, "section": section, "flags": f, **extra})

    for el in root.descendants:
        if stopped or not isinstance(el, Tag) or id(el) in consumed:
            continue
        if any(id(p) in consumed for p in el.parents):
            continue
        txt = clean(el.get_text(" "))
        if STOP_TEXT.lower() in txt.lower() and el.name in ("p", "div", "section") and len(txt) < 60:
            stopped = True
            continue
        label = (el.get("aria-label") or "").strip()
        if not label and (el.get("role") == "region" or el.name == "section"):
            hd = el.find(["h2", "h3"])          # live pages label regions with aria-labelledby -> heading
            label = hd.get_text(" ").strip() if hd else ""
        if el.get("role") == "region" or el.name == "section":
            if label.lower() == "in short":
                items = [clean(li.get_text(" ")) for li in el.find_all("li")]
                add("summary", "\n".join(items), items=items)
                consumed.add(id(el)); continue
            if label.lower().startswith("try it"):
                h = el.find(["h2", "h3"]); s = el.find("p")
                add("cta", (h.get_text(" ") if h else label) + (" — " + s.get_text(" ") if s else ""))
                consumed.add(id(el)); continue
        if el.get("role") == "tablist" or el.get("role") == "tabpanel":
            consumed.add(id(el)); continue          # panels come from the fetcher's clicked captures
        if el.name == "h1":
            meta["title"] = txt; add("title", txt); consumed.add(id(el)); continue
        if el.name in ("h2", "h3", "h4"):
            section = txt
            illustrative_section = bool(ILLUSTRATIVE.search(txt))
            add("heading", txt, level=int(el.name[1])); consumed.add(id(el)); continue
        if el.name == "figure":
            bq = el.find("blockquote")
            if bq:
                lines = [clean(p.get_text(" ")) for p in bq.find_all("p")] or [clean(bq.get_text(" "))]
                cap_el = el.find("figcaption") or (el.find("strong").parent if el.find("strong") else None)
                caption = clean(cap_el.get_text(" ")) if cap_el else label
                add("excerpt", "\n".join(l for l in lines if l), caption=caption or label)
            else:
                img = el.find("img")
                if img:
                    add("image", img.get("alt") or label or "image", src=img.get("src"))
            consumed.add(id(el)); continue
        if el.name == "table":
            rows = [" | ".join(clean(c.get_text(" ")) for c in tr.find_all(["th", "td"])) for tr in el.find_all("tr")]
            add("table", "\n".join(rows)); consumed.add(id(el)); continue
        if el.name in ("ul", "ol"):
            items = [clean(li.get_text(" ")) for li in el.find_all("li", recursive=False)] or \
                    [clean(li.get_text(" ")) for li in el.find_all("li")]
            add("list", "\n".join(items), items=items); consumed.add(id(el)); continue
        if el.name == "img":
            add("image", el.get("alt") or "image", src=el.get("src")); continue
        if el.name == "p":
            m = re.search(r"(\d+)\s*min read", txt)
            if m and meta["read_min"] is None and len(txt) < 80:
                meta["read_min"] = int(m.group(1))
                a = el.find("a")
                if a and a.get("href", "").startswith("/academy/"):
                    meta["topic"] = a["href"].split("/")[2]
                consumed.add(id(el)); continue
            if not meta["subtitle"] and blocks and blocks[-1]["type"] == "title":
                meta["subtitle"] = txt; add("subtitle", txt); consumed.add(id(el)); continue
            add("paragraph", txt); consumed.add(id(el)); continue

    # clicked tab panels (steps, galleries) go in as typed blocks, de-duplicated against the body
    body_text = " ".join(b["text"] for b in blocks)
    for p in raw.get("panels", []):
        t = clean(p.get("text", ""))
        if not t or t[:120] in body_text:
            continue
        typ = "step" if "step" in (p.get("tablist", "").lower()) else "tab"
        add(typ, t, tab=p.get("tab"), tablist=p.get("tablist"))

    for i, b in enumerate(blocks, 1):
        b["id"] = f"b{i:02d}"
        b["hash"] = sha(b["text"], 10)
    order = ["id", "type", "section", "text", "flags", "hash"]
    blocks = [{**{k: b[k] for k in order if k in b}, **{k: v for k, v in b.items() if k not in order}} for b in blocks]
    return {"meta": meta, "blocks": blocks}


def run(ctx):
    raw = ctx.read_json("01_fetch", "raw.json")
    ir = parse(raw)
    ir["meta"].update({"url": ctx.url, "slug": ctx.slug, "source_hash": raw["hash"], "fetched_at": raw.get("fetched_at")})
    n = len(ir["blocks"])
    if n < 8:
        raise StageFailed(f"Only {n} blocks found; the page may not have loaded properly.")
    types = {}
    for b in ir["blocks"]:
        types[b["type"]] = types.get(b["type"], 0) + 1
    flagged = {k: sum(1 for b in ir["blocks"] if b["flags"].get(k)) for k in ("illustrative", "disclaimer", "money", "dated", "sensitive")}
    if not any(b["type"] == "summary" for b in ir["blocks"]):
        ctx.log.emit("02_structure", "decision", "No 'In short' box found; coverage will be checked against headings instead.")
    ctx.write_json("02_structure", "article_ir.json", ir)
    ctx.log.emit("02_structure", "artifact",
                 f"Split into {n} blocks: " + ", ".join(f"{v} {k}" for k, v in sorted(types.items(), key=lambda x: -x[1])) + ".",
                 {"types": types, "flags": flagged, "read_min": ir["meta"]["read_min"]})
    for k, v in flagged.items():
        if v:
            say = {"illustrative": f"{v} block(s) hold made-up examples; their figures may only be spoken as examples.",
                   "disclaimer": f"{v} block(s) carry an 'indicative' disclaimer that must travel into the video.",
                   "money": f"{v} block(s) talk about money; strictest checks apply.",
                   "dated": f"{v} block(s) carry dates or deadlines; those are never spoken.",
                   "sensitive": f"{v} block(s) contain violent or sensitive content; excerpts will be described and never read aloud."}[k]
            ctx.log.emit("02_structure", "decision", say, {"flag": k, "count": v})
