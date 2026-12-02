"""Stage 01, fetch. Owner: code (Playwright), because it must open every tab and step identically on every run.

Fallback chain: Playwright (clicks every tab) -> plain HTTP (server-rendered HTML) -> stored snapshot.
Gate: every tab the page shows must have its panel captured.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path

from ..core import ROOT, StageFailed, sha

START = "Reading the article, opening every tab and step."
SNAP = ROOT / "data" / "snapshots"

JS_PANELS = """
async () => {
  const art = document.querySelector('article') || document.querySelector('main');
  const out = [];
  const lists = art ? [...art.querySelectorAll('[role=tablist]')] : [];
  for (const [li, list] of lists.entries()) {
    const tabs = [...list.querySelectorAll('[role=tab]')];
    for (const tab of tabs) {
      tab.click();
      await new Promise(r => setTimeout(r, 350));
      const id = tab.getAttribute('aria-controls');
      let panel = id ? document.getElementById(id) : null;
      if (!panel) panel = list.parentElement.parentElement.querySelector('[role=tabpanel]');
      out.push({tablist: list.getAttribute('aria-label') || ('tablist ' + (li + 1)),
                tab: (tab.innerText || '').replace(/\\s+/g, ' ').trim(),
                html: panel ? panel.innerHTML : '', text: panel ? panel.innerText : ''});
    }
  }
  return {panels: out, tab_count: lists.reduce((n, l) => n + l.querySelectorAll('[role=tab]').length, 0),
          html: art ? art.outerHTML : document.body.outerHTML, title: document.title};
}
"""


LOGO = ROOT / "data" / "brand" / "sherpa_logo.png"


def _save_logo(pg) -> None:
    """Balaji, 3 Dec: the brand kit is licensed; use only the Sherpa logo from the website.
    Captured once from the page header and reused on every end card."""
    if LOGO.exists():
        return
    try:
        el = pg.locator('a[href="/dashboard"] img, a[href="/dashboard"] svg, header img').first
        LOGO.parent.mkdir(parents=True, exist_ok=True)
        el.screenshot(path=str(LOGO), omit_background=True, timeout=5000)
    except Exception:
        pass   # not fatal: the end card falls back to the words "Sherpa by Pocket FM"


def fetch_playwright(url: str) -> dict:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 2000})
        pg.goto(url, wait_until="networkidle", timeout=60000)
        pg.wait_for_selector("article, main", timeout=20000)
        data = pg.evaluate(JS_PANELS)
        _save_logo(pg)
        b.close()
    data["source"] = "playwright"
    return data


def fetch_http(url: str) -> dict:
    import requests
    r = requests.get(url, timeout=30, headers={"user-agent": "Mozilla/5.0 (article-to-video agent)"})
    r.raise_for_status()
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(r.text, "lxml")
    art = soup.find("article") or soup.find("main") or soup.body
    tabs = art.select("[role=tab]") if art else []
    return {"html": str(art), "panels": [], "tab_count": len(tabs), "title": soup.title.string if soup.title else "",
            "source": "http"}


def load_snapshot(slug: str) -> dict:
    d = SNAP / slug
    data = json.loads((d / "raw.json").read_text(encoding="utf-8"))
    data["source"] = f"snapshot {data.get('fetched_at', '')}".strip()
    return data


def save_snapshot(slug: str, data: dict) -> None:
    d = SNAP / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "raw.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def run(ctx):
    log, slug = ctx.log, ctx.slug
    data, errors = None, []
    for name, fn in (("Playwright", lambda: fetch_playwright(ctx.url)),
                     ("plain HTTP", lambda: fetch_http(ctx.url)),
                     ("stored snapshot", lambda: load_snapshot(slug))):
        try:
            data = fn()
            if errors:
                log.emit("01_fetch", "fallback", f"Read the article with {name} after: {'; '.join(errors)}.",
                         {"used": name, "errors": errors})
            break
        except Exception as e:
            errors.append(f"{name} failed ({type(e).__name__})")
    if data is None:
        raise StageFailed("Could not read the article by any route: " + "; ".join(errors))

    data.setdefault("fetched_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    data["url"] = ctx.url
    data["hash"] = sha(data["html"] + json.dumps(data.get("panels", [])), 16)
    # coverage gate: every tab must have a captured panel (only checkable when tabs were clicked)
    tabs, panels = data.get("tab_count", 0), len([p for p in data.get("panels", []) if p.get("text", "").strip()])
    if data["source"] == "playwright":
        if panels < tabs:
            raise StageFailed(f"Found {tabs} tabs but captured only {panels} panels.")
        log.emit("01_fetch", "check_pass", f"Opened all {tabs} tabs and captured {panels} panels.",
                 {"tabs": tabs, "panels": panels})
        save_snapshot(slug, data)           # keep the freshest copy as the fallback
    else:
        log.emit("01_fetch", "decision", f"Using the {data['source']}; {tabs} tabs on the page were not clicked live.",
                 {"tabs": tabs, "panels": panels})
    ctx.write_json("01_fetch", "raw.json", data)
    log.emit("01_fetch", "artifact", f"Saved the article ({len(data['html']):,} characters, fingerprint {data['hash']}).",
             {"source": data["source"], "hash": data["hash"]})
