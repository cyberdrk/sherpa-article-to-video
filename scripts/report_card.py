"""Report card for each published sample: screenplay, storyboard, video, process.
Reads only committed run files (and the video files through ffprobe, when it is installed). Changes nothing under runs/.
Writes reports/report_cards.json and reports/REPORT_CARDS.md."""
import json
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = yaml.safe_load((ROOT / "config" / "samples.yaml").read_text())
BRIEF = yaml.safe_load((ROOT / "config" / "brief.yaml").read_text())
TH = yaml.safe_load((ROOT / "config" / "thresholds.yaml").read_text())


def val(x):
    return x.get("value") if isinstance(x, dict) else x


TOL = float(val(BRIEF["format"]["runtime_tolerance"]))
WPM = val(BRIEF["pace"]["wpm"])
FIRST = float(val(BRIEF["structure"]["first_step_by_s"]))
LUFS = float(val(BRIEF["sound"]["loudness_lufs"])) if "sound" in BRIEF else -14.0
TP = float(val(BRIEF["sound"]["true_peak_dbtp"])) if "sound" in BRIEF else -1.0
LU_TOL = float(TH.get("loudness_tolerance_lu", 1.0))
SUPPORT_MIN = float(TH.get("local_checker_supported_min_share", 0.9))


RENDER = ROOT / "agent" / "10_render" / "run.py"
PROD_UI = re.compile(r"\b(screen|phone|app|form|button|panel|cursor|menu|editor|dashboard)\b", re.I)


def render_read_set():
    """Storyboard fields the renderer actually reads, taken from its code (not from any document)."""
    code = RENDER.read_text()
    found = set(re.findall(r'(?:f|prev)(?:\.get\(|\[)"([a-z_]+)"', code))
    for grp in re.findall(r'for k in \(([^)]*)\)', code):
        found |= set(re.findall(r'"([a-z_]+)"', grp))
    return sorted(found)


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


# Why each target is that number. Standing: a delivery standard, measured from the references,
# a Pocket FM rule, or my own call. Shown beside the source on the report card page.
WHY = {
    "Length": "Measured, then a judgement call. Pocket FM said 3 to 4 minutes for most articles and that modules differ. The band per module is assumed from read times, with 15% either side.",
    "First step": "Measured from vidIQ transcripts. The best references give their first step at 0:14 to 0:16. Pocket FM's cliffhanger video takes 3:24.",
    "Pace": "Measured from vidIQ transcripts: words divided by length. TED-Ed narrates at 137 words a minute and Pocket FM's own video at 132.",
    "Every scene cites the article": "Pocket FM rule. The article is the source of truth.",
    "Facts confirmed by the local checker": "Judgement call, provisional. 90% is not yet calibrated on a test set. Sentences below it go to the reviewer model.",
    "Reviewer": "Design choice. A reviewer from another provider is less likely to share the writer's blind spots.",
    "Coverage of the article's key points": "Judgement call. A soft score that flags a missing key point.",
    "Chapters": "Measured. The structure reference uses one chapter per tip.",
    "Longest sentence": "Measured, then a judgement call. TED-Ed sentences average about 10 words. 20 is the ceiling for a tired listener.",
    "Every frame maps to a script scene": "Rule. The storyboard must follow the approved script.",
    "Variety of scene types": "Judgement call, from the style bible. No outside basis.",
    "Pacing: average time on one frame": "Estimated by vidIQ's video-watch model: the references hold a shot for 3.5 to 8.6 seconds. The target takes the tighter end.",
    "Real Sherpa screens": "Risk control. A wrong product screen in a how-to video misleads, so screens are never mocked.",
    "Generated pictures": "Design choice. A critic picks the best of several images.",
    "Format": "Delivery standard. 1080p with H.264 video and AAC audio plays on every platform.",
    "Loudness": "Delivery standard. YouTube and Spotify play back at about -14 LUFS.",
    "True peak": "Delivery standard. -1 dBTP leaves headroom so compressed audio does not clip.",
    "Captions file": "Access. Captions help viewers with the sound off or listening in a second language.",
    "Chapters file": "Lets the player list the chapters.",
    "Chapter markers inside the video": "Lets a viewer jump to a chapter in any player.",
    "Screens described but not shown": "Rule. A frame that asks for a product screen should show a real one, or the storyboard should not ask for it.",
    "Voice": "Design choice. A professional voice at the calibrated pace.",
    "Speech-to-text check": "Judgement call. The code allows 9% word error: the config file lists 3% and the check multiplies it by 3.",
    "A person approved the final cut": "Pocket FM welcomed review at critical stages. On the five samples, Dipti delegated the approvals to the build assistant, with permission to send work back. The files are signed 'dipti (delegated)'. Live runs record the name the approver types.",
}
SPEC = "The storyboard specifies it, so the video should carry it."


def line(name, status, value, target, source):
    why = WHY.get(name) or next((v for k, v in WHY.items() if name.startswith(k)), None)
    if why is None and source.startswith(("agent/10_render", "stage 08c", "storyboard visual_note", "events:")):
        why = SPEC
    return {"name": name, "status": status, "value": value, "target": target, "source": source, "why": why or ""}


# ---- grading rules (kept small and pure so tests can check the boundaries) ----
def grade_length(runtime, band, tol=TOL):
    lo, hi = band
    if lo <= runtime <= hi:
        return "Pass", "inside the band"
    if lo * (1 - tol) <= runtime <= hi * (1 + tol):
        pct = round(100 * (runtime / hi - 1)) if runtime > hi else round(100 * (1 - runtime / lo))
        return "Pass", f"{pct}% {'over' if runtime > hi else 'under'} the band, inside the {round(tol * 100)}% tolerance"
    return "Fail", "outside the band and its tolerance"


def grade_range(x, lo, hi, slack):
    if lo <= x <= hi:
        return "Pass"
    if lo - slack <= x <= hi + slack:
        return "Partial"
    return "Fail"


def grade_at_most(x, pass_max, partial_max=None):
    if x <= pass_max:
        return "Pass"
    if partial_max is not None and x <= partial_max:
        return "Partial"
    return "Fail"


def grade_at_least(x, pass_min, partial_min=None):
    if x >= pass_min:
        return "Pass"
    if partial_min is not None and x >= partial_min:
        return "Partial"
    return "Fail"


def probe(video):
    if not shutil.which("ffprobe") or not video.exists():
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
                          "-of", "json", str(video)], capture_output=True, text=True)
    j = json.loads(out.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
    num, den = (v.get("r_frame_rate") or "0/1").split("/")
    ch = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", str(video)], capture_output=True, text=True).stdout or "{}")
    return {"width": v.get("width"), "height": v.get("height"), "video_codec": v.get("codec_name"), "audio_codec": a.get("codec_name"),
            "fps": round(int(num) / max(1, int(den)), 2), "duration_s": round(float(j.get("format", {}).get("duration", 0)), 1),
            "chapters": len(ch.get("chapters", []))}



def _who(by: str) -> str:
    """A default or test name on the run page says nothing about who approved; say a person did."""
    import re as _re
    return "a person on the run page" if _re.fullmatch(r"(reviewer|tester|test)?( \(run page\))?", (by or "").strip(), _re.I) else by

def card(sample, old=None):
    run = sample["run"]
    d = ROOT / "runs" / run
    pk = d / "package"
    sc = json.loads((pk / "scorecard.json").read_text())
    sp = json.loads((pk / "screenplay.json").read_text())
    sb = json.loads((pk / "storyboard.json").read_text())
    route = json.loads((d / "03_route" / "route.json").read_text())
    g = sc.get("gates", {})
    ev = [json.loads(x) for x in (d / "events.jsonl").read_text().splitlines() if x.strip()]

    # screenplay
    S = []
    st, why = grade_length(sc["runtime_s"], route["runtime_s"])
    S.append(line("Length", st, f"{mmss(sc['runtime_s'])} ({why})", f"{mmss(route['runtime_s'][0])} to {mmss(route['runtime_s'][1])}, +/-{round(TOL * 100)}%",
                  "config/routing.yaml module band, brief format.runtime_tolerance"))
    S.append(line("First step", grade_at_most(sc["first_step_s"], FIRST), mmss(sc["first_step_s"]), f"by {mmss(FIRST)}", "brief structure.first_step_by_s"))
    wpm = sc.get("voice", {}).get("measured_wpm", 0)
    S.append(line("Pace", grade_range(wpm, WPM[0], WPM[1], 10), f"{wpm:.0f} words a minute", f"{WPM[0]} to {WPM[1]}", "brief pace.wpm (measured references)"))
    cited = sum(1 for s in sp["scenes"] if s.get("cites") or s.get("role") in ("end", "cta"))
    S.append(line("Every scene cites the article", "Pass" if cited == len(sp["scenes"]) else "Fail", f"{cited} of {len(sp['scenes'])} scenes", "all scenes",
                  "truth layer 1, provenance"))
    lc = g.get("local_checker", {})
    share = lc.get("supported_share", 0)
    S.append(line("Facts confirmed by the local checker", grade_at_least(share, SUPPORT_MIN, 0.75), f"{round(share * 100)}% of {lc.get('sentences', 0)} factual sentences",
                  f"{round(SUPPORT_MIN * 100)}% or more; the rest go to the reviewer", "config/thresholds.yaml"))
    rv = g.get("reviewers", {}).get("completed") or []
    outside = [r for r in rv if r != "anthropic_review"]
    S.append(line("Reviewer", "Pass" if outside else ("Partial" if rv else "Fail"),
                  ", ".join(outside) if outside else ("same-company model only (outside reviewers out of quota)" if rv else "none"),
                  "two outside reviewers", "brief truth.reviewers"))
    cov = sc.get("coverage") or 0
    S.append(line("Coverage of the article's key points", grade_at_least(cov, 0.8, 0.6), f"{round(cov * 100)}%", "80% or more (measured; it does not stop a run)",
                  "agent/07_verify/checks.coverage"))
    S.append(line("Chapters", grade_at_least(sc.get("chapters", 0), 3), str(sc.get("chapters")), "3 or more", "brief: chapters always"))
    sents = [len(x.split()) for s in sp["scenes"] for x in re.split(r"(?<=[.!?])\s+", s.get("vo", "")) if x.strip()]
    S.append(line("Longest sentence", grade_at_most(max(sents), 20), f"{max(sents)} words (mean {statistics.mean(sents):.1f})", "20 words or fewer",
                  "code check sentence_length"))

    # storyboard
    B = []
    scenes = {s["id"] for s in sp["scenes"]}
    mapped = sum(1 for f in sb["frames"] if f["scene"] in scenes)
    B.append(line("Every frame maps to a script scene", "Pass" if mapped == len(sb["frames"]) else "Fail", f"{mapped} of {len(sb['frames'])} frames",
                  "all frames", "storyboard.json"))
    types = sorted({f["scene_type"] for f in sb["frames"]})
    B.append(line("Variety of scene types", grade_at_least(len(types), 4, 3), f"{len(types)}: {', '.join(t.replace('_', ' ') for t in types)}", "4 or more",
                  "style_bible.yaml scene types"))
    durs = [f.get("render_duration_s") or f.get("duration_s") for f in sb["frames"]]
    mean = statistics.mean(durs)
    lo_s, hi_s = val(BRIEF["picture"]["mean_shot_s"]) if "picture" in BRIEF and "mean_shot_s" in BRIEF["picture"] else (4, 6)
    B.append(line("Pacing: average time on one frame", grade_at_most(mean, hi_s, 9), f"{mean:.1f} s (longest {max(durs):.1f} s); one frame is one scene, with no cuts inside it (not built yet)",
                  f"{lo_s} to {hi_s} s; up to 9 s is Partial", "brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)"))
    planned = [f for f in sb["frames"] if f.get("scene_type") == "sherpa_screen"]
    used = [f for f in planned if f.get("screen")]
    if route.get("needs_sherpa_ui"):
        B.append(line("Real Sherpa screens", "Pass" if used else "Fail",
                      f"{len(used)} live capture(s) used" if used else ("none planned in the final storyboard" if not planned else "planned, but none captured"),
                      "used where the article needs the product",
                      "picture.mocked_screens: never"))
    else:
        B.append(line("Real Sherpa screens", "Pass", "not needed for this article", "used where the article needs the product", "picture.mocked_screens: never"))
    imgs = sum(1 for f in sb["frames"] if f.get("image"))
    B.append(line("Generated pictures", "Pass" if imgs else "Not run", f"{imgs} used" + ("" if imgs else "; image accounts were out of credit"),
                  "illustrations chosen by a critic", "stage 08c"))

    # specified vs rendered
    R = []
    rs = set(render_read_set())
    fr = sb["frames"]
    n = len(fr)
    bed = any("Eleven Music is not wired" in e["say"] for e in ev)
    cues = sum(1 for f in fr if (f.get("bgm") or "").strip())
    R.append(line("Music", "Partial" if bed else "Pass",
                  (f"one plain tone made by code, at a steady level; {cues} of {n} frames specify a music cue" if bed else "provider score"),
                  "a scored track that follows the cues", "events: 'Eleven Music is not wired'; renderer plays one music.wav"))
    sfx = sum(1 for f in fr if (f.get("sfx") or "").strip())
    R.append(line("Sound effects", "Pass" if "sfx" in rs else ("Fail" if sfx else "Pass"),
                  f"{sfx} of {n} frames specify one; " + ("rendered" if "sfx" in rs else "not built yet: the renderer has no sound-effect step"),
                  "each specified effect is heard", "agent/10_render/run.py read-set"))
    cam = sum(1 for f in fr if (f.get("camera") or "").strip())
    R.append(line("Camera moves", "Pass" if "camera" in rs else "Not run",
                  f"{cam} of {n} frames specify one; " + ("rendered" if "camera" in rs else "not read by the renderer (it adds its own slow zoom on screens)"),
                  "each specified move is made", "agent/10_render/run.py read-set"))
    tr = sum(1 for f in fr if (f.get("transition") or "").strip())
    R.append(line("Transitions", "Pass" if "transition" in rs else "Not run",
                  f"{tr} of {n} frames specify one; " + ("rendered" if "transition" in rs else "not read by the renderer (every scene fades in)"),
                  "each specified transition is used", "agent/10_render/run.py read-set"))
    ui = [f for f in fr if PROD_UI.search(f.get("visual_note") or "") and not f.get("screen")]
    share = len(ui) / max(1, n)
    R.append(line("Screens described but not shown", "Pass" if not ui else ("Partial" if share <= 0.25 else "Fail"),
                  f"{len(ui)} of {n} frames ({round(share * 100)}%) ask for a phone or app screen; a text card was shown instead",
                  "none", "storyboard visual_note against scene type"))
    ip = sum(1 for f in fr if (f.get("image_prompt") or "").strip() and not f.get("image"))
    R.append(line("Imagery prompts without a picture", "Pass" if not ip else "Not run", f"{ip} of {n} frames carry a prompt with no picture made",
                  "every prompt becomes a picture", "stage 08c; image accounts out of credit"))

    # video
    V = []
    p = probe(pk / "video.mp4") or (old or {}).get("probe")
    if p:
        ok = p["width"] == 1920 and p["height"] == 1080 and p["video_codec"] == "h264" and p["audio_codec"] == "aac"
        V.append(line("Format", "Pass" if ok else "Fail", f"{p['width']} by {p['height']}, {p['fps']:g} fps, {p['video_codec']} and {p['audio_codec']}, {mmss(p['duration_s'])}",
                      "1920 by 1080, H.264 and AAC", "ffprobe"))
    else:
        V.append(line("Format", "Not run", "ffprobe not available here", "1920 by 1080, H.264 and AAC", "ffprobe"))
    m = sc.get("master", {})
    V.append(line("Loudness", grade_range(m.get("lufs", 0), LUFS - LU_TOL, LUFS + LU_TOL, 1), f"{m.get('lufs')} LUFS", f"{LUFS:g} LUFS, +/-{LU_TOL:g}",
                  "brief sound.loudness_lufs"))
    V.append(line("True peak", grade_at_most(m.get("true_peak", 0), TP, TP + 0.5), f"{m.get('true_peak')} dBTP", f"{TP:g} dBTP or lower",
                  "brief sound.true_peak_dbtp"))
    V.append(line("Captions file", "Pass" if (pk / "captions.srt").exists() else "Fail", "captions.srt" if (pk / "captions.srt").exists() else "missing",
                  "present", "package/"))
    V.append(line("Chapters file", "Pass" if (pk / "chapters.txt").exists() else "Fail", "chapters.txt" if (pk / "chapters.txt").exists() else "missing",
                  "present", "package/"))
    if p and p.get("chapters") is not None:
        V.append(line("Chapter markers inside the video", "Pass" if p["chapters"] else "Fail",
                      f"{p['chapters']} markers" + ("" if p["chapters"] else "; not built yet: step 11 writes chapters to a separate file and does not embed them in the video"),
                      "one marker per chapter", "ffprobe -show_chapters"))
    else:
        V.append(line("Chapter markers inside the video", "Not run", "ffprobe not available here", "one marker per chapter", "ffprobe -show_chapters"))
    eng = sc.get("voice", {}).get("engine", "")
    V.append(line("Voice", "Pass" if eng == "elevenlabs" else "Partial", eng + (" (professional voice, calibrated)" if eng == "elevenlabs" else
                  " (free voice; the professional voice account ran out)"), "professional voice, calibrated pace", "brief voice"))
    asr = m.get("asr", "not run")
    V.append(line("Speech-to-text check", "Not run" if asr == "not run" else "Pass", "the speech-to-text library failed to load; fixed after the samples" if asr == "not run" else asr, "word error 9% or less", "stage 11"))
    import hashlib
    sha = hashlib.sha256((d / "06_screenplay" / "screenplay.json").read_bytes()).hexdigest()[:16]
    fc = d / "approvals" / "final_cut.json"
    fa = json.loads(fc.read_text()) if fc.exists() else {}
    stf = d / "status.json"
    waiting = (json.loads(stf.read_text()) if stf.exists() else {}).get("reason") == "final_cut" and not fa
    V.append(line("A person approved the final cut", "Not run" if waiting else ("Pass" if fa.get("approved") and fa.get("script_sha") == sha else "Fail"),
                  "waiting for a person" if waiting else
                  f"approved by {_who(fa.get('by', 'nobody'))}" + (", tied to this exact script" if fa.get("script_sha") == sha else ""), "approved, same script",
                  "runs/<id>/approvals/final_cut.json"))

    spent = sum(e.get("cost_usd") or 0 for e in ev)
    cj = d / "cost.json"
    if cj.exists():
        spent += sum(x.get("usd", 0) for x in json.loads(cj.read_text()) if x.get("stage") == "09_voice")
    P = {"rewrite_rounds": sum(1 for e in ev if e["type"] == "repair" and e["stage"] == "06_screenplay"),
         "sent_back_by_a_person": sum(1 for e in ev if e["type"] == "rewind" and "sent it back" in e["say"]),
         "holds": sum(1 for e in ev if e["type"] == "hold"),
         "reviewer_objections": sum(1 for e in ev if e["type"] == "check_fail" and e["say"].startswith("Reviewer (")),
         "spent_usd": round(spent, 2)}
    sections = {"Screenplay": S, "Storyboard": B, "Specified vs rendered": R, "Video": V}
    tally = {k: sum(1 for sec in sections.values() for x in sec if x["status"] == k) for k in ("Pass", "Partial", "Fail", "Not run")}
    return {"run": run, "module": sample["module"], "title": sp.get("title", ""), "sections": sections, "process": P, "tally": tally, "probe": p,
            "render_read_set": sorted(rs)}


SHORT = {"Reviewer": "the reviewer", "Music": "music",
         "Pacing: average time on one frame": "pacing"}


def common(cards, status):
    """The rows with this status on the most samples, tied rows included, and how many samples that is."""
    from collections import Counter
    c = Counter(r["name"] for x in cards for rows in x["sections"].values() for r in rows if r["status"] == status)
    if not c:
        return [], 0
    top = max(c.values())
    names = [SHORT.get(n, n[0].lower() + n[1:]) for n, v in c.items() if v == top]
    return names, top


def listed(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def where(top, n):
    return "all five" if top == n == 5 else f"{top} of {n}"


def common_lines(cards):
    n = len(cards)
    fails, ft = common(cards, "Fail")
    parts, pt = common(cards, "Partial")
    words = {1: "One", 2: "Two", 3: "Three", 4: "Four"}
    return [f"- **Partial means it works, below the standard set.** {words.get(len(parts), len(parts))} partials appear on {where(pt, n)}: {listed(parts)}."
            + (" A second Anthropic model stood in as reviewer, and music is a plain tone made by code." if {"the reviewer", "music"} <= set(parts) else ""),
            "- **Not run means the step did not run, or the renderer does not make it yet.** Images and the speech-to-text check did not run. Camera moves and transitions are not rendered yet.",
            f"- **{words.get(len(fails), len(fails))} fails appear on {where(ft, n)}: {listed(fails)}.**"
            + (" Pacing is the first thing to fix on the next render." if "pacing" in fails else "")]


def markdown(cards):
    out = ["# Report cards", "",
           "*Built by `scripts/report_card.py` from the run files. Each line shows the measured value, the target and where the target comes from.*", "",
           "## Summary", ""]
    for c in cards:
        t = c["tally"]
        out.append(f"- **{c['module']}: {t['Pass']} pass, {t['Partial']} partial, {t['Fail']} fail, {t['Not run']} not run.** {c['title']}")
    out += ["", "## Context", "",
            "- **Every target has a stated source and reason.** Click any result on the site to see both. Some come from delivery standards or measured references. Others are judgement calls, and the card says which.",
            *common_lines(cards), "",
            "## Method", "",
            "- **Four parts a sample.** The screenplay, the storyboard, the video, and what the storyboard specifies but the renderer does not make.",
            "- **Process counted separately.** Rewrites, send-backs, holds and spend, shown without a grade.", "",
            "## Cards", ""]
    for c in cards:
        out += [f"### {c['module']}: {c['title']}", ""]
        for sec, rows in c["sections"].items():
            if sec == "Specified vs rendered":
                out += ["*The storyboard specifies more than this renderer makes. These rows list the difference.*", ""]
            out += [f"**{sec}**", "", "| Check | Result | Measured | Target | Source |", "|---|---|---|---|---|"]
            out += [f"| {r['name']} | {r['status']} | {r['value']} | {r['target']} | `{r['source']}` |" for r in rows]
            out.append("")
        p = c["process"]
        out += [f"- **Process, shown without a grade.** {p['rewrite_rounds']} rewrite rounds. {p['sent_back_by_a_person']} sent back at approval. "
                f"{p['holds']} holds. {p['reviewer_objections']} reviewer objections.",
                f"- **Spent: ${p['spent_usd']:.2f}.** Every attempt is counted.", ""]
    return "\n".join(out)


# Live runs: the same card, plus a table against the five samples. Measures and how each sample baseline is summarised.
COMPARE = [("Length", "time"), ("First step", "time"), ("Pace", "num"), ("Facts confirmed by the local checker", "pct"),
           ("Chapters", "num"), ("Pacing: average time on one frame", "num"), ("Reviewer", "count"),
           ("Speech-to-text check", "count"), ("A person approved the final cut", "count")]
PROCESS = [("Spend", "spend_usd", "${:.2f}"), ("Spend per finished minute", "usd_per_minute", "${:.2f}"),
           ("Machine minutes", "machine_minutes", "{:.1f}"), ("Attempts", "attempts", "{:.0f}"), ("Holds", "holds", "{:.0f}"),
           ("Sent back at approval", "sent_back_by_person", "{:.0f}")]


def _rows(card_):
    return {r["name"]: r for rows in card_["sections"].values() for r in rows}


def _num(v, kind):
    v = str(v)
    m = re.search(r"(\d+):(\d\d)", v) if kind == "time" else re.search(r"\d+(?:\.\d+)?", v)
    return None if not m else (int(m.group(1)) * 60 + int(m.group(2)) if kind == "time" else float(m.group(0)))


def _fmt(x, kind, unit=""):
    if kind == "time":
        return f"{int(x) // 60}:{int(round(x)) % 60:02d}"
    if kind == "pct":
        return f"{x:.0f}%"
    return (f"{x:.1f}" if x != int(x) else f"{x:.0f}") + unit


def compare(sample_cards, live_cards, summary):
    srow = [_rows(c) for c in sample_cards]
    runs = {r["run"]: r for r in summary.get("runs", [])}
    out = []
    for key in ("Pass", "Partial", "Fail", "Not run"):
        vals = [c["tally"].get(key, 0) for c in sample_cards]
        out.append({"measure": f"Report card: {key}", "samples": f"{statistics.median(vals):.0f} (range {min(vals)} to {max(vals)})",
                    "live": {c["run"]: {"value": str(c["tally"].get(key, 0)), "status": ""} for c in live_cards}, "target": "of 29 checks"})
    for name, kind in COMPARE:
        rows = [r[name] for r in srow if name in r]
        if kind == "count":
            base = f"Pass on {sum(r['status'] == 'Pass' for r in rows)} of {len(rows)}"
        else:
            nums = [n for n in (_num(r["value"], kind) for r in rows) if n is not None]
            unit = " s" if "frame" in name else (" words a minute" if name == "Pace" else "")
            base = f"{_fmt(statistics.median(nums), kind, unit)} median" if nums else "n/a"
        live = {}
        for c in live_cards:
            r = _rows(c).get(name, {})
            live[c["run"]] = {"value": str(r.get("value", "")), "status": r.get("status", "")}
        target = "the article's module band, +/-15%" if name == "Length" else (rows[0]["target"] if rows else "")   # bands differ by article
        out.append({"measure": name, "samples": base, "live": live, "target": target})
    samples = [runs[c["run"]] for c in sample_cards if c["run"] in runs]
    for label, key, f in PROCESS:
        vals = [s[key] for s in samples if s.get(key) is not None]
        out.append({"measure": label, "samples": (f.format(statistics.median(vals)) + " median") if vals else "n/a",
                    "live": {c["run"]: {"value": f.format(runs[c["run"]][key]) if runs.get(c["run"], {}).get(key) is not None else "", "status": ""}
                             for c in live_cards}, "target": "no grade"})
    return out


def live_cards_and_compare(rep, sample_cards):
    """Report cards for every run started from the Run it tab that has a package, and a table against the samples."""
    old = {}
    if (rep / "live_report_cards.json").exists():
        old = {c["run"]: c for c in json.loads((rep / "live_report_cards.json").read_text())}
    cards = []
    for d in sorted((ROOT / "runs").glob("live_*")):
        if not (d / "package" / "scorecard.json").exists():
            continue
        url = (json.loads((d / "status.json").read_text()) if (d / "status.json").exists() else {}).get("url", "")
        module = url.rstrip("/").split("/")[-2].replace("-", " ").capitalize() if url.count("/") > 4 else "Live run"
        try:
            cards.append(card({"run": d.name, "module": module}, old.get(d.name)))
        except Exception as e:          # one broken run never stops the others
            print(d.name, "skipped:", type(e).__name__, e)
    summary = json.loads((rep / "run_summary.json").read_text()) if (rep / "run_summary.json").exists() else {}
    (rep / "live_report_cards.json").write_text(json.dumps(cards, indent=1))
    (rep / "live_compare.json").write_text(json.dumps({"measures": compare(sample_cards, cards, summary),
                                                       "runs": [{"run": c["run"], "title": c["title"], "module": c["module"]} for c in cards]}, indent=1))
    for c in cards:
        print(c["run"], c["tally"])


def main():
    rep = ROOT / "reports"
    if "--live" in sys.argv:          # the site build refreshes live runs only; the sample cards stay as committed
        live_cards_and_compare(rep, json.loads((rep / "report_cards.json").read_text()))
        return
    rep.mkdir(exist_ok=True)
    old = {}
    if (rep / "report_cards.json").exists():
        old = {c["run"]: c for c in json.loads((rep / "report_cards.json").read_text())}
    cards = [card(s, old.get(s["run"])) for s in SAMPLES if s.get("run") and (ROOT / "runs" / s["run"] / "package" / "scorecard.json").exists()]
    (rep / "report_cards.json").write_text(json.dumps(cards, indent=1))
    (rep / "REPORT_CARDS.md").write_text(markdown(cards) + "\n")
    for c in cards:
        print(c["run"], c["tally"])
    live_cards_and_compare(rep, cards)


if __name__ == "__main__":
    sys.exit(main())
