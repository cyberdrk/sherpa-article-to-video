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
            f'<a href="index.html">Article to Video</a><em><a href="https://sherpa.pocketfm.com/academy" target="_blank" rel="noopener">Sherpa Academy</a> · <a href="https://www.pocketfm.com" target="_blank" rel="noopener">Pocket FM</a></em></div>{NAV}'
            f'<button id="theme">Light</button></header><main>{body}</main><script src="config.js"></script><script src="theme.js"></script>'
            f'<script src="nav.js"></script><script src="cost.js"></script><script src="tour.js"></script></body></html>')


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", s).lower()).strip("-")[:48] or "section"


def note_html(md_text, web=True):
    """The note as HTML: a title block, then one numbered panel per ## section (shared by the site and the PDF)."""
    html = markdown.markdown(md_text, extensions=["tables"])
    parts = re.split(r"<h2>(.*?)</h2>", html)
    head, secs = parts[0], list(zip(parts[1::2], parts[2::2]))
    h1 = re.search(r"<h1>(.*?)</h1>", head)
    title = h1.group(1) if h1 else "The note"
    meta = re.sub(r"<h1>.*?</h1>", "", head, flags=re.S).strip()
    meta = re.sub(r"^<p>(.*)</p>$", r"\1", meta, flags=re.S)
    pdf = '<a class="pdfbtn" href="note.pdf" download>&#8595; Download the PDF</a>' if web else ""
    out = (f'<div class="notehead"><div><div class="kicker">Prepared for Pocket FM by Dipti Kulkarni · Updated 7 December 2026</div>'
           f'<h1>{title}</h1><p class="notemeta">{meta}</p></div>{pdf}</div>')
    flow = ROOT / "web" / "flowchart.svg"
    for i, (h, body) in enumerate(secs, 1):
        if web and h == "What I did" and flow.exists():
            body = ('<h3 id="the-pipeline">The pipeline</h3><figure class="flow">' + flow.read_text()
                    + '</figure><p class="muted">Each step, with its checks and what happens when it fails: '
                    '<a href="how.html#pipeline">How it works</a>.</p>' + body)
        body = re.sub(r"<h3>(.*?)</h3>", lambda m: f'<h3 id="{_slug(m.group(1))}">{m.group(1)}</h3>', body)
        out += (f'<section class="nsec" id="{_slug(h)}"><div class="nhead"><span class="nnum">{i}</span><h2>{h}</h2></div>'
                f'<div class="nbody">{body}</div></section>')
    if web:
        out = re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" target="_blank" rel="noopener">', out)
        out = out.replace("<!-- COST_SLIDER -->", '<div class="card" id="cost"></div>')
    else:
        out = out.replace("<!-- COST_SLIDER -->", "")
    return out


NAV = ('<nav><a href="index.html#samples">Samples</a><a href="index.html#run">Run it</a><a href="note.html">The note</a>'
       '<a href="index.html#cost-sec">Cost</a><a href="how.html">How it works</a><a href="references.html">References</a><a href="report.html">Report cards</a></nav>')


def screenplay_md(sp, sb):
    """Same table as stage 12 (agent/12_package), used to preview a paused run's script before it is packaged."""
    by = {f["scene"]: f for f in sb.get("frames", [])}
    rows = ["| # | Time | What we hear (VO) | What we see | Sound | Cites |", "|---|---|---|---|---|---|"]
    for s in sp["scenes"]:
        f = by.get(s["id"], {})
        t = f.get("render_start_s", f.get("start_s", 0)) or 0
        see = f"**{(f.get('scene_type') or '').replace('_', ' ')}**: {s.get('visual_note', '')}<br>On screen: *{s.get('on_screen', '')}*"
        rows.append(f"| {s['id']} | {int(t // 60)}:{int(t % 60):02d} | {s.get('vo', '')} | {see} | {s.get('bgm', '')} {s.get('sfx', '')} | {', '.join(s.get('cites', []))} |")
    chap = "\n".join(f"- {c['title']}" for c in sp.get("chapters", []))
    cuts = "\n".join(f"- {c.get('what')}: {c.get('why')}" for c in sp.get("cut_log", []))
    return f"# {sp.get('title', '')}\n\n## Chapters\n{chap}\n\n## Screenplay\n\n" + "\n".join(rows) + f"\n\n## What was cut, and why\n{cuts or '- nothing'}\n"


def spent(run_dir):
    """Model calls across every attempt (event log) plus the voice charges in cost.json. From 5 Dec that ledger keeps every recording across pauses."""
    f = run_dir / "events.jsonl"
    models = sum((json.loads(l).get("cost_usd") or 0.0) for l in f.read_text().splitlines() if l.strip()) if f.exists() else 0.0
    return models + voice_spent(run_dir)


def voice_spent(run_dir):
    c = run_dir / "cost.json"
    return sum(x.get("usd", 0) for x in json.loads(c.read_text()) if x.get("stage") == "09_voice") if c.exists() else 0.0


def live_runs():
    """Every run started from the Run it tab, newest first, for the Live runs list on the home page.
    Spend, machine time and approvals come from reports/run_summary.json. Approval notes are left out:
    a note can quote the article, and the article text stays out of the public site."""
    rs = ROOT / "reports" / "run_summary.json"
    rows = {r["run"]: r for r in json.loads(rs.read_text())["runs"]} if rs.exists() else {}
    out = []
    for d in sorted((ROOT / "runs").glob("live_*"), reverse=True):
        st = json.loads((d / "status.json").read_text()) if (d / "status.json").exists() else {}
        r, pk = rows.get(d.name, {}), d / "package"
        sp = json.loads((pk / "screenplay.json").read_text()) if (pk / "screenplay.json").exists() else {}
        apps = []
        for f in sorted((d / "approvals").glob("*.json"), key=lambda p: json.loads(p.read_text()).get("at", "")) if (d / "approvals").exists() else []:
            a = json.loads(f.read_text())
            apps.append({"gate": a.get("gate"), "approved": a.get("approved"), "by": str(a.get("by", "")).replace(" (run page)", ""), "at": a.get("at", "")})
        stamp = d.name.split("_")[1]
        out.append({"run": d.name, "title": sp.get("title") or d.name.split("_", 2)[-1].replace("_", " ").capitalize(),
                    "url": st.get("url", ""), "started": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[8:10]}:{stamp[10:12]} UTC",
                    "status": st.get("status", ""), "reason": st.get("reason", ""), "base": f"runs/{d.name}/package",
                    "has_video": (pk / "video.mp4").exists(), "has_script": (pk / "screenplay.md").exists(),
                    "has_board": (pk / "storyboard.html").exists(), "runtime": fmt_t(r.get("runtime_s")),
                    "spend_usd": r.get("spend_usd"), "machine_minutes": r.get("machine_minutes"), "attempts": r.get("attempts"),
                    "holds": r.get("holds", 0), "sent_back": r.get("sent_back_by_person", 0), "approvals": apps,
                    "reviewers": r.get("final_reviewers", [])})
    return out


def fmt_t(s):
    return f"{int(s // 60)}:{int(s % 60):02d}" if s is not None else "n/a"


def how_data(samples):
    """Numbers for how.html, all counted from the sample runs' event logs."""
    out = {"runs": {}, "totals": {}}
    keys = ("repair", "rewind", "hold", "cache_hit", "fallback", "check_fail", "approval_requested")
    for s in samples:
        d = ROOT / "runs" / (s.get("run") or "-")
        f = d / "events.jsonl"
        if not f.exists():
            continue
        ev = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        r = {k: sum(1 for e in ev if e["type"] == k) for k in keys}
        r["reviewer_objections"] = sum(1 for e in ev if e["type"] == "check_fail" and e["say"].startswith("Reviewer ("))
        r["sent_back"] = sum(1 for e in ev if e["type"] == "rewind" and "sent it back" in e["say"])
        r["crash"] = sum(1 for e in ev if e["type"] == "fallback" and " crashed (" in e["say"])
        r["tool_fallback"] = r["fallback"] - r["crash"]
        r["rewind_auto"] = r["rewind"] - r["sent_back"]
        r["spent"] = round(spent(d), 2)
        r["voice_spent"] = round(voice_spent(d), 2)
        sbs, sbp = {}, {}
        for e in ev:
            c = e.get("cost_usd") or 0
            if c:
                sbs[e["stage"]] = sbs.get(e["stage"], 0) + c
                pv = (e.get("detail") or {}).get("provider", "other")
                sbp[pv] = sbp.get(pv, 0) + c
        if r["voice_spent"]:
            sbs["09_voice"] = sbs.get("09_voice", 0) + r["voice_spent"]
            sbp["elevenlabs"] = sbp.get("elevenlabs", 0) + r["voice_spent"]
        for name, m in (("spend_by_stage", sbs), ("spend_by_provider", sbp)):
            for k, v in m.items():
                out["totals"].setdefault(name, {}).setdefault(k, 0)
                out["totals"][name][k] = round(out["totals"][name][k] + v, 2)
        by_stage = {}
        for e in ev:
            if e["type"] in ("repair", "rewind", "hold", "fallback", "check_fail"):
                by_stage.setdefault(e["stage"], {}).setdefault(e["type"], 0)
                by_stage[e["stage"]][e["type"]] += 1
            prov = (e.get("detail") or {}).get("provider")
            if prov and e["type"] in ("artifact", "cache_hit"):
                k = "calls" if e["type"] == "artifact" else "reused"
                by_stage.setdefault(e["stage"], {}).setdefault(k, 0)
                by_stage[e["stage"]][k] += 1
        r["by_stage"] = by_stage
        out["runs"][s["run"]] = r
        for k, v in r.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out["totals"][k] = round(out["totals"].get(k, 0) + v, 2)
        for st, m in by_stage.items():
            for k, v in m.items():
                out["totals"].setdefault("by_stage", {}).setdefault(st, {}).setdefault(k, 0)
                out["totals"]["by_stage"][st][k] += v
    return out


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(ROOT / "web", SITE)
    # Inline the flowchart into the How page, so it shows without JavaScript and in both themes.
    how, flow = SITE / "how.html", ROOT / "web" / "flowchart.svg"
    if how.exists() and flow.exists():
        how.write_text(how.read_text().replace('<figure class="flow" id="flow" aria-label="Pipeline flowchart"></figure>',
                                               '<figure class="flow" id="flow">' + flow.read_text() + '</figure>', 1))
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
        spj, sbj = d / "06_screenplay" / "screenplay.json", d / "08_storyboard" / "storyboard.json"
        if not pk.exists() and spj.exists():
            # paused for approval: publish a preview of the script and storyboard so the approver can read them
            sp = json.loads(spj.read_text())
            sb = json.loads(sbj.read_text()) if sbj.exists() else {"frames": []}
            html = markdown.markdown(screenplay_md(sp, sb), extensions=["tables"])
            html = '<p class="kicker">Preview: waiting for approval</p>' + html
            (out / "package" / "screenplay.html").write_text(page(f"Screenplay preview: {sp.get('title', d.name)} · Article to Video", html)
                                                              .replace('href="style.css"', 'href="../../../style.css"').replace('src="config.js"', 'src="../../../config.js"')
                                                              .replace('src="theme.js"', 'src="../../../theme.js"').replace('src="nav.js"', 'src="../../../nav.js"')
                                                              .replace('src="tour.js"', 'src="../../../tour.js"').replace('<script src="cost.js"></script>', '')
                                                              .replace('href="index.html', 'href="../../../index.html'))
            if (d / "08_storyboard" / "storyboard.html").exists():
                shutil.copy(d / "08_storyboard" / "storyboard.html", out / "package" / "storyboard.html")
        if pk.exists():
            for f in pk.iterdir():
                shutil.copy(f, out / "package" / f.name)
            if (pk / "screenplay.md").exists():
                html = markdown.markdown((pk / "screenplay.md").read_text(), extensions=["tables"])
                html = ('<p class="muted">Each scene cites numbered blocks of the article, such as b37. The public repo stores no article text, '
                        'so check a line against the live article.</p>\n' + html)
                spt = json.loads((pk / "screenplay.json").read_text()).get("title", d.name) if (pk / "screenplay.json").exists() else d.name
                (out / "package" / "screenplay.html").write_text(page(f"Screenplay: {spt} · Article to Video", html).replace('href="style.css"', 'href="../../../style.css"')
                                                                  .replace('src="config.js"', 'src="../../../config.js"').replace('src="theme.js"', 'src="../../../theme.js"')
                                                                  .replace('src="nav.js"', 'src="../../../nav.js"').replace('src="tour.js"', 'src="../../../tour.js"')
                                                                  .replace('<script src="cost.js"></script>', '').replace('href="index.html', 'href="../../../index.html')
                                                                  .replace('href="note.html"', 'href="../../../note.html"').replace('href="how.html"', 'href="../../../how.html"'))
            if (pk / "captions.srt").exists():
                (out / "package" / "captions.vtt").write_text(srt_to_vtt((pk / "captions.srt").read_text()))
            if (pk / "scorecard.json").exists() and d.name in {s.get("run") for s in samples}:
                costs.append(("premium", spent(d)))
    rc_file = ROOT / "reports" / "report_cards.json"
    tallies = {c["run"]: c["tally"] for c in json.loads(rc_file.read_text())} if rc_file.exists() else {}
    for s in samples:
        if not s.get("run"):
            continue
        pk = ROOT / "runs" / s["run"] / "package"
        if not (pk / "scorecard.json").exists():
            continue
        c = json.loads((pk / "scorecard.json").read_text())
        sp = json.loads((pk / "screenplay.json").read_text())
        gates = c.get("gates", {})
        rv = gates.get("reviewers", {}).get("completed") or []
        who = "second Claude model" if rv == ["anthropic_review"] else (", ".join(rv) or "none")
        lc = gates.get("local_checker", {})   # the reason for the same-company reviewer is said once, under "How they are checked"
        gate_txt = f"Facts confirmed by the local checker: {round(100 * lc.get('supported_share', 0))}% · reviewer: {who}"
        published.append({"module": s["module"], "title": sp.get("title", ""), "run": s["run"], "base": f"runs/{s['run']}/package",
                          "runtime": fmt_t(c.get("runtime_s")), "first_step": fmt_t(c.get("first_step_s")),
                          "chapters": c.get("chapters"), "gates": gate_txt, "tally": tallies.get(s["run"], {}), "voice": {"elevenlabs": "ElevenLabs", "kokoro": "Kokoro (free)"}.get(c.get("voice", {}).get("engine", ""), c.get("voice", {}).get("engine", ""))})
    (SITE / "samples.json").write_text(json.dumps(published, indent=1))
    (SITE / "live_runs.json").write_text(json.dumps(live_runs(), indent=1))
    prem = [c for s, c in costs if s == "premium" and c > 0]
    summary = {"premium_per_video": round(sum(prem) / len(prem), 2) if prem else 45, "lean_per_video": 2.03,
               "per_vertical": 1.2, "rerender_changed_scene": 0.6,
               "measured": f"{len(prem)} sample runs, every attempt counted" if prem else ""}
    (SITE / "cost_summary.json").write_text(json.dumps(summary, indent=1))
    note = ROOT / "NOTE.md"
    if note.exists():
        body = note_html(note.read_text(), web=True)
        (SITE / "note.html").write_text(page("The note · Article to Video", body + '<p class="muted" style="margin-top:20px"><a href="note.pdf" download>Download the full note as a PDF</a>. It adds the pipeline, every decision and how it runs.</p>'))
    if (ROOT / "reports" / "report_cards.json").exists():
        shutil.copy(ROOT / "reports" / "report_cards.json", SITE / "report_cards.json")
    if (ROOT / "reports" / "run_summary.json").exists():
        shutil.copy(ROOT / "reports" / "run_summary.json", SITE / "run_summary.json")
    if (ROOT / "reports" / "live_compare.json").exists():
        shutil.copy(ROOT / "reports" / "live_compare.json", SITE / "live_compare.json")
    if (ROOT / "docs" / "note.pdf").exists():
        shutil.copy(ROOT / "docs" / "note.pdf", SITE / "note.pdf")
    if (ROOT / "docs" / "img").exists():
        shutil.copytree(ROOT / "docs" / "img", SITE / "docs" / "img")
    (SITE / "how_data.json").write_text(json.dumps(how_data(samples), indent=1))
    models = yaml.safe_load((ROOT / "config" / "models.yaml").read_text())
    (SITE / "api.json").write_text(json.dumps({"models": {k: v for k, v in models.items() if isinstance(v, str)}}, indent=1))
    print(f"site built: {len(published)} samples, {len(runs)} runs")


if __name__ == "__main__":
    main()
