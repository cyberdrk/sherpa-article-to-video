"""Stage 08b, Sherpa screens. Owner: code (Playwright). A product screen must be the real screen on a known date.
Public pages open without a login (checked 3 Dec): home, series, earnings, academy. The editor needs sign-in.
Fallback: a stored capture (data/screens/), then a different scene type. Never a mocked screen."""
from __future__ import annotations
from datetime import date
from pathlib import Path
import shutil

from ..core import ROOT

START = "Capturing real Sherpa screens for the frames that need them."
PAGES = {"home": "https://sherpa.pocketfm.com/", "series": "https://sherpa.pocketfm.com/creations",
         "earnings": "https://sherpa.pocketfm.com/earn", "academy": "https://sherpa.pocketfm.com/academy"}
STORE = ROOT / "data" / "screens"


def capture(page: str, out: Path) -> bool:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
            pg.goto(PAGES[page], wait_until="networkidle", timeout=45000)
            pg.wait_for_timeout(2500)
            pg.screenshot(path=str(out))
            b.close()
        STORE.mkdir(parents=True, exist_ok=True)
        shutil.copy(out, STORE / f"{page}.png")
        return True
    except Exception:
        return False


def run(ctx):
    sb = ctx.read_json("08_storyboard", "storyboard.json")
    d = ctx.stage_dir("08b_capture")
    changed = False
    for f in sb["frames"]:
        if f.get("scene_type") != "sherpa_screen":
            continue
        page = (f.get("sherpa_page") or "home").lower()
        if page not in PAGES:
            ctx.log.emit("08b_capture", "decision", f"Scene {f['scene']} asks for '{page}', which needs a sign-in; switching to a kinetic-type frame. No mock screens.")
            f["scene_type"], changed = "kinetic_type", True
            continue
        out = d / f"scene_{f['scene']}_{page}.png"
        if capture(page, out):
            f["screen"] = str(out.relative_to(ctx.run_dir)); f["screen_date"] = date.today().isoformat()
            ctx.log.emit("08b_capture", "artifact", f"Captured the live Sherpa {page} page for scene {f['scene']}.", {"page": page})
        elif (STORE / f"{page}.png").exists():
            shutil.copy(STORE / f"{page}.png", out)
            f["screen"] = str(out.relative_to(ctx.run_dir)); f["screen_date"] = "stored capture"
            ctx.log.emit("08b_capture", "fallback", f"Live capture failed; using the stored capture of the {page} page for scene {f['scene']}.")
        else:
            f["scene_type"], changed = "kinetic_type", True
            ctx.log.emit("08b_capture", "fallback", f"No capture of the {page} page available; scene {f['scene']} becomes kinetic type. No mock screens.")
        changed = True
    if changed:
        ctx.write_json("08_storyboard", "storyboard.json", sb)
