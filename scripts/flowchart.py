"""Draw the pipeline as a flowchart: web/flowchart.svg. Used by the How page, the note page and the PDF.

Colours follow the site: blue is code, violet is a model, pink is a person, grey is a hold.
Text takes the page's colour where the page defines --text, so it works in light and dark.
"""
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "flowchart.svg"

W, H = 1100, 890
DY = 150  # room for the reference band above the per-article pipeline
BW, BH = 184, 50
C = {"code": "#7FA6E8", "model": "#8B5CF6", "person": "#E51A4D", "hold": "#8A8F98", "ref": "#14A39A"}
parts = []


def text(x, y, lines, size=13, weight=400, anchor="middle"):
    dy = size + 3
    y0 = y - (len(lines) - 1) * dy / 2
    spans = "".join(f'<tspan x="{x}" y="{y0 + i * dy:.1f}">{html.escape(t)}</tspan>' for i, t in enumerate(lines))
    parts.append(f'<text class="t" text-anchor="{anchor}" dominant-baseline="middle" font-size="{size}" font-weight="{weight}">{spans}</text>')


def box(x, y, lines, kind, w=BW, h=BH, fell=False):
    """fell=True: in the sample runs this step fell back to a cheaper tool. Drawn dashed, with a dagger."""
    dash = ' stroke-dasharray="6 4"' if fell else ""
    if fell:
        lines = [lines[0] + " \u2020"] + lines[1:]
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{C[kind]}" fill-opacity=".16" stroke="{C[kind]}" stroke-width="1.6"{dash}/>')
    text(x + w / 2, y + h / 2, lines)
    return {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}


def diamond(cx, cy, lines, kind, w=210, h=96, fell=False):
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    dash = ' stroke-dasharray="6 4"' if fell else ""
    if fell:
        lines = [lines[0] + " \u2020"] + lines[1:]
    parts.append(f'<polygon points="{pts}" fill="{C[kind]}" fill-opacity=".16" stroke="{C[kind]}" stroke-width="1.6"{dash}/>')
    text(cx, cy, lines, size=12)
    return {"l": (cx - w / 2, cy), "r": (cx + w / 2, cy), "t": (cx, cy - h / 2), "b": (cx, cy + h / 2)}


def arrow(points, label=None, at=None, dashed=False, anchor="middle"):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    parts.append(f'<path d="{d}" class="a" fill="none" stroke-width="1.6"{dash} marker-end="url(#h)"/>')
    if label:
        text(at[0], at[1], label if isinstance(label, list) else [label], size=11.5, anchor=anchor)


# Row 0: the reference band, done once before any run
xs = [30, 245, 460, 675, 890]
parts.append(f'<rect x="14" y="14" width="{W - 28}" height="{DY - 30}" rx="14" fill="{C["ref"]}" fill-opacity=".05" '
             f'stroke="{C["ref"]}" stroke-dasharray="6 5" stroke-width="1.4"/>')
text(30, 32, ["0  Once, before any run: the inputs that set the rules"], size=12.5, weight=600, anchor="start")
y0 = 50
r0 = [box(xs[0], y0, ["Pocket FM's answers,", "3 Dec: 14 settings"], "ref"),
      box(xs[1], y0, ["Audit of 58 articles:", "data/inventory.csv"], "ref"),
      box(xs[2], y0, ["Reference videos: 6 of", "17, chosen with vidIQ"], "ref"),
      box(xs[3], y0, ["Measure: transcripts,", "vidIQ watch estimates"], "ref"),
      box(xs[4], y0, ["config/brief.yaml: each", "setting has a source"], "ref")]
arrow([r0[2]["r"], r0[3]["l"]])
arrow([r0[3]["r"], r0[4]["l"]])
arrow([(r0[0]["t"][0], r0[0]["t"][1]), (r0[0]["t"][0], 44), (r0[4]["t"][0], 44), r0[4]["t"]])

# Row 1: read and plan, left to right
y1 = 40 + DY
r1 = [box(xs[0], y1, ["1  Fetch the article"], "code"),
      box(xs[1], y1, ["2  Split into", "numbered blocks"], "code"),
      box(xs[2], y1, ["3  Route by module:", "format and length"], "code"),
      box(xs[3], y1, ["4  List every claim,", "step and example"], "model"),
      box(xs[4], y1, ["5  Plan the scenes"], "model")]
for a, b in zip(r1, r1[1:]):
    arrow([a["r"], b["l"]])
arrow([(r0[4]["b"][0] + 40, r0[4]["b"][1]), (r1[4]["t"][0] + 40, r1[4]["t"][1])], dashed=True)
arrow([r0[1]["b"], (r0[1]["b"][0], y0 + BH + 22), (r1[2]["t"][0], y0 + BH + 22), r1[2]["t"]], dashed=True)
text(r1[2]["t"][0] + 10, y0 + BH + 48, ["format, length band, money flag"], size=11.5, anchor="start")
text(r0[4]["b"][0] + 30, (r0[4]["b"][1] + r1[4]["t"][1]) / 2 + 14, ["every run reads these rules"], size=11.5, anchor="end")

# Row 2: write and check, right to left
y2 = 190 + DY
write = box(890, y2, ["6  Write the screenplay,", "every line cited"], "model")
check = diamond(650, y2 + BH / 2, ["7  Every line passes", "15 code checks, a fact-", "checker and a reviewer?"], "code", w=230, h=104, fell=True)
board = box(296, y2, ["8  Storyboard: one", "frame per scene"], "model")
gate1 = diamond(115, y2 + BH / 2, ["Person approves", "script and storyboard?", "(money articles: also", "every figure)"], "person", w=200, h=112)
arrow([r1[4]["b"], write["t"]])
arrow([write["l"], check["r"]])
arrow([check["l"], board["r"]], "yes", ((check["l"][0] + board["r"][0]) / 2, check["l"][1] - 12))
arrow([board["l"], gate1["r"]])
# repair loop below row 2
yl = y2 + BH + 40
arrow([check["b"], (check["b"][0], yl), (write["b"][0], yl), write["b"]],
      "no: rewrite the failing scenes, 5 rewrites per script", (check["b"][0] + 150, yl + 13))
# rewind to planning above row 2
yr = y1 + BH + 30
arrow([(check["t"][0], check["t"][1]), (check["t"][0], yr), (r1[4]["b"][0] - 50, yr), (r1[4]["b"][0] - 50, r1[4]["b"][1])],
      "wrong length: back to planning", (check["t"][0] + 112, yr - 11))

# Row 3: make the video, left to right
y3 = 380 + DY
r3 = [box(xs[0], y3, ["8b  Capture live", "Sherpa screens"], "code"),
      box(xs[1], y3, ["8c  Images, picked", "by a critic"], "model", fell=True),
      box(xs[2], y3, ["9  Record the voice,", "135 to 145 words a min"], "code", fell=True),
      box(xs[3], y3, ["10  Render with", "HyperFrames"], "code", fell=True),
      box(xs[4], y3, ["11  Loudness, captions,", "chapters (FFmpeg)"], "code")]
arrow([gate1["b"], (gate1["b"][0], y3 - 18), (r3[0]["t"][0], y3 - 18), r3[0]["t"]], "yes", (gate1["b"][0] + 16, y3 - 30), anchor="start")
ys = yl + 42
arrow([gate1["l"], (12, gate1["l"][1]), (12, ys), (write["b"][0] - 40, ys), (write["b"][0] - 40, write["b"][1])], dashed=True)
text(140, ys + 13, ["no: back to step 6 or 8, as the approver picks, with a note"], size=11.5, anchor="start")
for a, b in zip(r3, r3[1:]):
    arrow([a["r"], b["l"]])

# Row 4: approve and publish, right to left
y4 = 530 + DY
pack = box(890, y4, ["12  Package: video,", "captions, scorecard"], "code")
gate2 = diamond(700, y4 + BH / 2, ["Person approves", "the final cut?"], "person", w=200, h=86)
pub = box(360, y4, ["13  Add to the", "video library"], "code")
hold = box(30, y4, ["Hold: stop, say why,", "open an issue"], "hold")
arrow([r3[4]["b"], pack["t"]])
arrow([pack["l"], gate2["r"]])
arrow([gate2["l"], pub["r"]], "yes", ((gate2["l"][0] + pub["r"][0]) / 2, gate2["l"][1] - 12))
yb = gate2["b"][1] + 18
arrow([gate2["b"], (gate2["b"][0], yb), (gate2["b"][0] + 70, yb)], dashed=True)
back = box(gate2["b"][0] + 72, yb - 20, ["no: back to the step at fault, 6, 8,", "9 or 11, which reads the note"], "person", w=300, h=40)
text(hold["b"][0] + 2, y4 + BH + 18, ["Any step that runs out of repairs or fallbacks"], size=11, anchor="middle")

# What ran in the samples, so the diagram does not overstate the design
text(30, H - 34, ["\u2020 In the 5 samples this step fell back, because provider accounts ran out of credit: 7, a second Claude model reviewed in place of Gemini and OpenAI;",
                  "8c, no images were made; 9, Kokoro voiced 2 of 5 videos; 10, the music is a plain tone made by code. The video is a voiced animatic: no camera moves or sound effects."],
     size=11, anchor="start")
# legend
lx, ly = 30, H - 72
for i, (k, lab) in enumerate([("code", "Code: the same answer every time"), ("model", "Model: judgement"),
                              ("person", "A person decides"), ("hold", "Hold"), ("ref", "Done once, before any run")]):
    x = lx + [0, 260, 420, 570, 660][i]
    parts.append(f'<rect x="{x}" y="{ly - 10}" width="14" height="14" rx="3" fill="{C[k]}" fill-opacity=".5" stroke="{C[k]}"/>')
    text(x + 20, ly - 3, [lab], size=12, anchor="start")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
       'aria-label="Flowchart: once, before any run, answers from Pocket FM, an audit of 58 articles and six reference videos set the rules. Then for each article: read the article, write and check the screenplay with a repair loop, '
       'a person approves the script, the video is made, a person approves the final cut, then it is published. Any step can hold.">'
       '<style>.t{fill:var(--text,#1d1d1f);font-family:Inter,system-ui,-apple-system,Segoe UI,Arial,sans-serif}'
       '.a{stroke:var(--muted,#6b7280)}#h path{fill:var(--muted,#6b7280)}</style>'
       '<defs><marker id="h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
       '<path d="M0,0 L10,5 L0,10 z"/></marker></defs>'
       + "".join(parts) + "</svg>\n")
OUT.write_text(svg)
print(f"wrote {OUT.relative_to(ROOT)}")
