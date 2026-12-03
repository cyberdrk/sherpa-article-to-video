"""Print NOTE.md to docs/note.pdf with the site's note styling (A4, Pocket FM pink, clickable sources).
Needs Playwright's Chromium (`playwright install chromium`), or set CHROMIUM to a Chrome binary."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_site import note_html  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "note.pdf"

CSS = """
@page{size:A4;margin:14mm 13mm 16mm}
*{box-sizing:border-box}
body{font:10.4pt/1.45 Inter,"Helvetica Neue",Arial,sans-serif;color:#1A1216;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
a{color:#C8143F;text-decoration:none;border-bottom:1px solid #F3B3C3}
.notehead{border-left:6px solid #E51A4D;padding:2px 0 4px 14px;margin:0 0 12px}
.kicker{font:700 8pt ui-monospace,Menlo,monospace;letter-spacing:.09em;text-transform:uppercase;color:#C8143F}
h1{font-size:22pt;line-height:1.1;margin:4px 0 4px;letter-spacing:-.02em}
.notemeta{color:#5E5560;font-size:9pt;margin:0}
.nsec{border:1px solid #EEDDE3;border-radius:10px;margin:0 0 11px;background:#fff;overflow:hidden}
.nsec:nth-of-type(even){background:#FFF6F8}
.nhead{display:flex;gap:9px;align-items:center;padding:6px 14px;background:linear-gradient(90deg,#E51A4D,#B5123C);color:#fff;break-after:avoid}
.nhead h2{margin:0;font-size:13pt;color:#fff}
.nnum{font:700 9pt ui-monospace,Menlo,monospace;background:rgba(255,255,255,.22);border-radius:999px;min-width:20px;height:20px;display:inline-grid;place-items:center}
.nbody{padding:4px 16px 8px}
.nbody ul{margin:6px 0;padding-left:16px}.nbody li{margin:3.5px 0}
.nbody strong{color:#1A1216}
.nbody h3{font-size:11pt;color:#C8143F;margin:12px 0 5px;padding-left:8px;border-left:3px solid #E51A4D;break-after:avoid}
table{border-collapse:collapse;width:100%;font-size:8.6pt;margin:6px 0 8px;break-inside:avoid}
th{background:#FCE4EA;color:#9E0F33;text-align:left;font-weight:700;font-size:7.8pt;text-transform:uppercase;letter-spacing:.03em;padding:4px 6px;border-bottom:1.5px solid #E51A4D}
td{padding:4px 6px;border-bottom:1px solid #F1E3E8;vertical-align:top}
tr:nth-child(even) td{background:#FFF8FA}
td:first-child{font-weight:600}
code{font:8.6pt ui-monospace,Menlo,monospace;background:#F7EDF0;padding:0 3px;border-radius:3px}
em{color:#5E5560}
"""


def main():
    md = (ROOT / "NOTE.md").read_text()
    body = note_html(md, web=False)
    html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Article to Video: decision note</title><style>{CSS}</style></head><body>{body}</body></html>'
    tmp = ROOT / "docs" / "_note_print.html"
    tmp.write_text(html)
    from playwright.sync_api import sync_playwright
    exe = os.environ.get("CHROMIUM")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_timeout(200)
        foot = ('<div style="width:100%;font:7.5pt Arial,sans-serif;color:#8A7F84;padding:0 13mm;display:flex;justify-content:space-between">'
                '<span>Article to Video · decision note · Pocket FM</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        pg.pdf(path=str(OUT), format="A4", print_background=True, display_header_footer=True,
               header_template="<span></span>", footer_template=foot,
               margin={"top": "13mm", "bottom": "15mm", "left": "12mm", "right": "12mm"})
        b.close()
    tmp.unlink()
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
