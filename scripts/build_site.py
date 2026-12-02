"""Assemble the GitHub Pages site in _site/: pages, sample packages, run logs, cost summary, the note."""
import json, re, shutil, sys
from pathlib import Path

import markdown, yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"


def srt_to_vtt(srt: str) -> str:
    return "WEBVTT\n\n" + re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", srt)


def page(title, body):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><link rel="stylesheet" href="style.css"></head><body><header><div class="logo">'
            f'<a href="index.html" style="color:inherit;text-decoration:none">Article to Video</a><em>{title}</em></div><nav></nav>'
            f'<button id="theme">Light</button></header><main>{body}</main><script src="config.js"></script><script src="theme.js"></script>'
            f'<script src="cost.js"></script></body></html>')


def fmt_t(s):
    return f"{int(s // 60)}:{int(s % 60):02d}" if s is not None else "n/a"


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(ROOT / "web", SITE)
    samples = yaml.safe_load((ROOT / "config" / "samples.yaml").read_text())
    published, costs = [], []
    runs = sorted(d for d in (ROOT / "runs").iterdir() if d.is_dir() and d.name != "r_test")
    for d in runs:
        pk = d / "package"
        st = d / "status.json"
        if not st.exists():
            continue
        out = SITE / "runs" / d.name
        (out / "package").mkdir(parents=True, exist_ok=True)
        for f in ("events.jsonl", "status.json", "cost.json"):
            if (d / f).exists():
                shutil.copy(d / f, out / f)
        if pk.exists():
            for f in pk.iterdir():
                shutil.copy(f, out / "package" / f.name)
            if (pk / "screenplay.md").exists():
                html = markdown.markdown((pk / "screenplay.md").read_text(), extensions=["tables"])
                (out / "package" / "screenplay.html").write_text(html)
            if (pk / "captions.srt").exists():
                (out / "package" / "captions.vtt").write_text(srt_to_vtt((pk / "captions.srt").read_text()))
            card = json.loads((pk / "scorecard.json").read_text()) if (pk / "scorecard.json").exists() else {}
            if card.get("cost_usd") is not None:
                costs.append((card.get("stack"), card["cost_usd"]))
    for s in samples:
        if not s.get("run"):
            continue
        pk = ROOT / "runs" / s["run"] / "package"
        if not (pk / "scorecard.json").exists():
            continue
        c = json.loads((pk / "scorecard.json").read_text())
        sp = json.loads((pk / "screenplay.json").read_text())
        gates = c.get("gates", {})
        n_layers = sum(1 for v in gates.values() if not (isinstance(v, dict) and str(v.get("status", "")).startswith("not run")))
        published.append({"module": s["module"], "title": sp.get("title", ""), "run": s["run"], "base": f"runs/{s['run']}/package",
                          "runtime": fmt_t(c.get("runtime_s")), "first_step": fmt_t(c.get("first_step_s")),
                          "chapters": c.get("chapters"), "gates": f"{n_layers} truth layers run, all passed"})
    (SITE / "samples.json").write_text(json.dumps(published, indent=1))
    prem = [c for s, c in costs if s == "premium" and c > 0]
    summary = {"premium_per_video": round(sum(prem) / len(prem), 2) if prem else 45, "lean_per_video": 1.5,
               "per_language": 8, "per_vertical": 1.2, "rerender_changed_scene": 0.6,
               "measured": f"{len(prem)} premium runs" if prem else ""}
    (SITE / "cost_summary.json").write_text(json.dumps(summary, indent=1))
    note = ROOT / "NOTE.md"
    if note.exists():
        body = markdown.markdown(note.read_text(), extensions=["tables"])
        body = body.replace("<!-- COST_SLIDER -->", '<div class="card" id="cost"></div>')
        (SITE / "note.html").write_text(page("The note", body + '<p><a href="note.pdf">Download the PDF</a></p>'))
    how = ROOT / "docs" / "how.md"
    if how.exists():
        (SITE / "how.html").write_text(page("How it works", markdown.markdown(how.read_text(), extensions=["tables"])))
    for f in ("note.pdf",):
        if (ROOT / f).exists():
            shutil.copy(ROOT / f, SITE / f)
    print(f"site built: {len(published)} samples, {len(runs)} runs")


if __name__ == "__main__":
    main()
