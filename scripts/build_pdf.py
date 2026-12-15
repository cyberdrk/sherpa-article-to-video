"""Build docs/note.pdf: a printable summary of the whole submission, in nine sections, each linked to its page on the site.
Text comes from NOTE.md, web/how_content.json, web/how.html and the sample run files, so the PDF never drifts from the site.
Needs Playwright's Chromium (`playwright install chromium`), or set CHROMIUM to a Chrome binary."""
import html as H
import json
import os
import re
import sys
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "note.pdf"
S = "https://cyberdrk.github.io/sherpa-article-to-video"
REPO = "https://github.com/cyberdrk/sherpa-article-to-video"
VOICE = {"elevenlabs": "ElevenLabs", "kokoro": "Kokoro (free)"}

CSS = """
@page{size:A4}
.flow svg{display:block;width:100%;height:auto}
*{box-sizing:border-box}
body{font:9.8pt/1.45 Inter,"Helvetica Neue",Arial,sans-serif;color:#1A1216;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
a{color:#1558D6;text-decoration:underline;text-decoration-color:#9DB8EE;text-underline-offset:2px}
.top{border-left:6px solid #E51A4D;padding:2px 0 2px 14px;margin:0 0 10px}
.kicker{font:700 7.6pt ui-monospace,Menlo,monospace;letter-spacing:.09em;text-transform:uppercase;color:#C8143F}
h1{font-size:22pt;line-height:1.1;margin:3px 0 3px;letter-spacing:-.02em}
.sub{margin:0 0 6px;color:#3D3439;font-size:10.5pt}
.links{font-size:9pt;margin:0}.links a{margin-right:4px}
.sec{border:1px solid #EEDDE3;border-radius:10px;margin:0 0 10px;overflow:hidden;background:#fff}
.sec.keep{break-inside:avoid}
.sh{display:flex;gap:9px;align-items:center;padding:6px 12px;background:#FDF0F3;box-shadow:inset 4px 0 0 #E51A4D;border-bottom:1px solid #F3E1E7;break-after:avoid}
.sh h2{margin:0;font-size:12.5pt;color:#1A1216;flex:1}
.num{font:700 8.5pt ui-monospace,Menlo,monospace;background:#E51A4D;color:#fff;border-radius:999px;min-width:20px;height:20px;display:inline-grid;place-items:center}
.sh a{font-size:8.4pt;white-space:nowrap}
.sb{padding:5px 14px 8px}
.sb ul{margin:4px 0;padding-left:15px}.sb li{margin:3px 0}
h3{font-size:10.2pt;color:#C8143F;margin:10px 0 4px;padding-left:7px;border-left:3px solid #E51A4D;break-after:avoid}
h3 a{font-size:8.2pt;font-weight:400;margin-left:6px}
table{border-collapse:collapse;width:100%;font-size:8.3pt;margin:5px 0 7px}
tr{break-inside:avoid}
th{background:#FCE4EA;color:#8E0E2E;text-align:left;font-weight:700;font-size:7.4pt;text-transform:uppercase;letter-spacing:.03em;padding:4px 5px;border-bottom:1.5px solid #E51A4D}
td{padding:4px 5px;border-bottom:1px solid #F1E3E8;vertical-align:top}
tr:nth-child(even) td{background:#FFF8FA}
td.rk{font:800 12pt Inter,Arial,sans-serif;color:#C8143F;width:22px}
code{font:8.2pt ui-monospace,Menlo,monospace;background:#F7EDF0;padding:0 3px;border-radius:3px}
.muted{color:#5E5560}
.tag{display:inline-block;font:700 6.8pt ui-monospace,Menlo,monospace;text-transform:uppercase;letter-spacing:.04em;padding:1px 6px;border-radius:999px;white-space:nowrap}
.t-risk{background:#FDEBDF;color:#A33A0A}.t-pfm{background:#FCE4EA;color:#B5123C}.t-meas{background:#E3ECFB;color:#1F4E9E}.t-cost{background:#E1F2E8;color:#1E6B45}.t-judge{background:#EEEAFB;color:#4B3A9E}
.lane{display:grid;grid-template-columns:118px 1fr;gap:8px;align-items:center;margin:5px 0}
.lane b.l{font-size:7.4pt;text-transform:uppercase;letter-spacing:.06em;color:#5E5560}
.row{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.st{border:1px solid #E5D7DD;border-left:4px solid #7FA6E8;border-radius:7px;padding:3px 7px;font-size:8.2pt;background:#fff}
.st small{display:block;color:#5E5560;font-size:7pt}.st i{font:600 7pt ui-monospace,Menlo,monospace;font-style:normal;color:#8A7F84;margin-right:3px}
.st.model{border-left-color:#8B5CF6}.st.person{border-left-color:#E51A4D;background:#FDF0F3}
.ar{color:#B9AFB3}
.legend{font-size:7.8pt;color:#5E5560;margin:6px 0 2px}.legend span{margin-right:12px}.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.day h4{margin:8px 0 4px;font-size:9.4pt;break-after:avoid}.day h4 span{font:700 7.4pt ui-monospace,Menlo,monospace;color:#C8143F;margin-right:6px;text-transform:uppercase}
.items{display:grid;grid-template-columns:1fr 1fr;gap:5px 8px}
.day p{margin:0;font-size:8.2pt;line-height:1.38;border:1px solid #F1E3E8;border-radius:7px;padding:5px 8px;background:#FFFBFC;break-inside:avoid}.day p b{font-weight:700}.day p em{font:700 6.6pt ui-monospace,Menlo,monospace;font-style:normal;text-transform:uppercase;color:#8A7F84;margin-right:4px}
.try li{margin:4px 0}
"""


def md(text):
    return markdown.markdown(text, extensions=["tables"])


def note_sections():
    """NOTE.md split into {heading: body} for ## and ### headings."""
    out, cur, buf = {}, None, []
    for line in (ROOT / "NOTE.md").read_text().splitlines():
        m = re.match(r"^#{2,3} (.+)$", line)
        if m:
            if cur:
                out[cur] = "\n".join(buf).strip()
            cur, buf = m.group(1).strip(), []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf).strip()
    return out


def sec(n, title, link, body, keep=False):
    lk = f'<a href="{link}">Open on the site</a>' if link else ""
    return f'<div class="sec{" keep" if keep else ""}"><div class="sh"><span class="num">{n}</span><h2>{title}</h2>{lk}</div><div class="sb">{body}</div></div>'


def mmss(x):
    return f"{int(x // 60)}:{int(x % 60):02d}" if x is not None else "n/a"


def samples_table():
    rows = []
    for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text()):
        pk = ROOT / "runs" / (s.get("run") or "-") / "package"
        if not (pk / "scorecard.json").exists():
            continue
        c = json.loads((pk / "scorecard.json").read_text())
        title = json.loads((pk / "screenplay.json").read_text()).get("title", "")
        r, base = s["run"], f"{S}/runs/{s['run']}/package"
        eng = c.get("voice", {}).get("engine", "")
        rows.append(f'<tr><td>{H.escape(s["module"])}</td><td><a href="{base}/video.mp4">{H.escape(title)}</a></td><td>{mmss(c.get("runtime_s"))}</td>'
                    f'<td>{mmss(c.get("first_step_s"))}</td><td>{c.get("chapters")}</td><td>{VOICE.get(eng, eng)}</td>'
                    f'<td><a href="{base}/screenplay.html">Screenplay</a> · <a href="{base}/storyboard.html">Storyboard</a> · '
                    f'<a href="{S}/track.html?run={r}">Run</a> · <a href="{S}/report.html#{r}">Report card</a></td></tr>')
    return ('<table><tr><th>Module</th><th>Video (opens the MP4)</th><th>Length</th><th>First step</th><th>Chapters</th><th>Voice</th><th>Also</th></tr>'
            + "".join(rows) + "</table>"
            + '<p class="muted" style="margin:2px 0 0">Each passed all 15 code checks. A second Anthropic model reviewed them, because the outside reviewers were out of quota.</p>')


def pipeline(stages):
    out = []
    for lane in stages:
        chips = []
        for i, s in enumerate(lane["items"]):
            own = s["own"]
            chips.append(('<span class="ar">→</span>' if i else "")
                         + f'<span class="st {own}"><i>{H.escape(s["n"])}</i><b>{H.escape(s["name"])}</b><small>{H.escape(s.get("sub") or own)}</small></span>')
        out.append(f'<div class="lane"><b class="l">{H.escape(lane["lane"])}</b><div class="row">{"".join(chips)}</div></div>')
    return ("".join(out)
            + '<div class="legend"><span><i style="background:#7FA6E8"></i>Code: same answer every time</span><span><i style="background:#8B5CF6"></i>Model: judgement</span>'
              '<span><i style="background:#E51A4D"></i>A person decides</span></div>'
            + '<p style="margin:4px 0 0">A line that fails a check sends only its scene back to be rewritten. A script of the wrong length goes back to planning. '
              'A person can send the script back with a note. If repairs run out, the run holds and says why. Nothing unchecked ships.</p>')


def journey(days, kind):
    blocks = []
    for d in days:
        items = "".join(f'<p><em>{H.escape(kind[e[0]])}</em><b>{H.escape(e[1])}.</b> {H.escape(e[2])}</p>' for e in d["e"])
        blocks.append(f'<div class="day"><h4><span>{H.escape(d["d"])}</span>{H.escape(d["h"])}</h4><div class="items">{items}</div></div>')
    return "".join(blocks)


def decisions(dec, basis):
    bad = lambda d: next((c.split(": ", 1)[1] for c in d.get("cons", []) if c.startswith("Trade-off")), "")
    rows = "".join(f'<tr><td class="rk">{i}</td><td><b>{H.escape(d["h"])}</b><br><span class="muted">{"hard to undo" if d.get("door") == "one" else "easy to change"}</span></td>'
                   f'<td>{H.escape(d["x"])}</td><td>{H.escape(d["y"])}</td><td>{H.escape(bad(d))}</td></tr>'
                   for i, d in enumerate(dec, 1))
    return ('<p style="margin:2px 0 4px">Four of the ten are hard to undo later, so they got the most thought.</p>'
            '<table><tr><th>#</th><th>Decision</th><th>Instead of</th><th>Why</th><th>Trade-off</th></tr>' + rows + '</table>'
            '<p class="muted" style="margin:2px 0 0">Every setting lives in <code>config/brief.yaml</code> with its source.</p>')


def infra(items):
    rows = "".join(f'<tr><td><b>{H.escape(d["h"])}</b></td><td>{H.escape(d["c"])}</td><td>{H.escape(d["y"])}</td></tr>' for d in items)
    return '<table><tr><th>Part</th><th>Choice</th><th>Why</th></tr>' + rows + '</table>'


def limits():
    t = (ROOT / "web" / "how.html").read_text()
    ul = re.search(r'<ul class="limits">(.*?)</ul>', t, re.S).group(1)
    items = re.findall(r"<li><b>(.*?)</b>\s*(.*?)</li>", ul, re.S)
    fix = lambda x: re.sub(r'href="(?!http)', 'href="' + S + '/', x)
    li = "".join(f"<li><b>{b}</b> {fix(x)}</li>" for b, x in items)
    return f"<ul>{li}</ul>"


def main():
    N = note_sections()
    content = json.loads((ROOT / "web" / "how_content.json").read_text())
    context = md(N["Context"])
    how_worked = N["Results"].split("### ")[0]
    cost = N["Cost"].replace("<!-- COST_SLIDER -->", "")
    refs_table = "\n".join(l for l in N["The six picks"].splitlines() if l.startswith("|"))
    compare = ('<table><tr><th>Measure</th><th>Target</th><th>This build</th><th>References</th><th>Pocket FM today</th></tr>'
               '<tr><td>Time to the first useful step</td><td>By 0:30</td><td>0:10 median</td><td>0:14 to 1:41</td><td>3:24</td></tr>'
               '<tr><td>Words a minute</td><td>135 to 145</td><td>129 to 154</td><td>137 to 224</td><td>132</td></tr>'
               '<tr><td>Seconds per shot</td><td>4 to 6</td><td>10 to 18</td><td>3.5 to 8.6 (vidIQ estimates)</td><td>About 5.5</td></tr></table>')
    try_it = ('<ul class="try">'
              f'<li><strong>Take the guided tour.</strong> Fourteen steps across the site, about two minutes: <a href="{S}/?tour=1">{S.replace("https://", "")}/?tour=1</a></li>'
              f'<li><strong>Run it on any article.</strong> Paste a Sherpa academy URL and the demo passcode, which is sent separately. '
              f'A run takes about 45 minutes of machine time and pauses for approval twice, or three times when the article has money figures: <a href="{S}/#run">Run it on an article</a></li>'
              f'<li><strong>Replay a finished run.</strong> The Gold run, decision by decision: <a href="{S}/track.html?run=s02_gold">Watch the run</a></li>'
              f'<li><strong>Read the code and run the tests.</strong> <a href="{REPO}">GitHub repository</a>; <code>pytest</code> runs 93 tests in about a second.</li></ul>')
    numbers = (f'<h3>Results per video<a href="{S}/report.html">Report cards</a></h3>' + md(how_worked)
               + f'<h3>Cost and time against the market<a href="{S}/#cost-sec">Cost on the site</a></h3>' + md(cost)
               + f'<h3>Reference videos<a href="{S}/references.html">Reference videos page</a></h3>'
               + '<p style="margin:2px 0 4px">Six videos, chosen from 17 with vidIQ data, set the numbers in the brief.</p>' + md(refs_table) + '<p style="margin:6px 0 2px"><b>How the samples compare.</b> The first step lands early; frames are held too long.</p>' + compare
               + '<h3>Sources</h3>' + md(N["Sources"]))
    body = (
        '<div class="top"><div class="kicker">Prepared for Pocket FM by Dipti Kulkarni · Updated 7 December 2026</div>'
        '<h1>Article to Video</h1><p class="sub">An agent that turns any Sherpa academy article into a cited screenplay, a storyboard and a video.</p>'
        f'<p class="links"><a href="{S}/?tour=1">Guided tour</a> · <a href="{S}/">Site and live runs</a> · <a href="{S}/note.html">The note</a> · '
        f'<a href="{S}/report.html">Report cards</a> · <a href="{REPO}">Code</a></p></div>'
        + sec(1, "Summary", f"{S}/note.html#summary", md(N["Summary"]), True)
        + sec(2, "Context", f"{S}/note.html#context", context, True)
        + sec("2b", "Reference videos", f"{S}/references.html", md(N["Reference videos"]) + "<h3>Measured, and the setting it produced</h3>" + md(N["Measured, and the setting it produced"]), True)
        + sec("2c", "Product and result metrics", f"{S}/report.html#kpi", "<h3>Product metrics</h3>" + md(N["Product metrics"]) + "<h3>Result metrics</h3>" + md(N["Result metrics"]) + "<h3>Other metrics and gaps</h3>" + md(N["Other metrics and gaps"]))
        + sec(3, "Five sample videos, one per module", f"{S}/#samples", samples_table(), True)
        + sec(4, "The pipeline, stage by stage", f"{S}/how.html#pipeline", '<div class="flow">' + (ROOT / "web" / "flowchart.svg").read_text() + '</div>', True)
        + sec(5, "Ten decisions", f"{S}/how.html#decisions", decisions(content["decisions"], content["basis"]))
        + sec(6, "Learning loop", f"{S}/how.html#learning", md(N["Learning loop"]), True)
        + sec("6b", "Where it runs", f"{S}/how.html#infra", infra(content.get("infra_short", [])), True)
        + sec(7, "Limits and next steps", f"{S}/how.html#limits", limits() + "<h3>Next steps</h3>" + md(N["Next steps"]), True)
        + sec(8, "Try it yourself", f"{S}/#run", try_it, True)
        + sec(9, "What the numbers show", f"{S}/references.html#numbers", numbers)
    )
    page = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Article to Video</title><style>{CSS}</style></head><body>{body}</body></html>'
    tmp = ROOT / "docs" / "_note_print.html"
    tmp.write_text(page)
    from playwright.sync_api import sync_playwright
    exe = os.environ.get("CHROMIUM")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page()
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_timeout(200)
        foot = ('<div style="width:100%;font:7.5pt Arial,sans-serif;color:#8A7F84;padding:0 12mm;display:flex;justify-content:space-between">'
                '<span>Article to Video · Dipti Kulkarni · Pocket FM</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        pg.pdf(path=str(OUT), format="A4", print_background=True, display_header_footer=True,
               header_template="<span></span>", footer_template=foot,
               margin={"top": "12mm", "bottom": "14mm", "left": "11mm", "right": "11mm"})
        b.close()
    if "--keep-html" not in sys.argv:
        tmp.unlink()
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
