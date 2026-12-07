"""Stage 09, voice (with 09a calibration). Text to speech, one file per scene.
Chain: ElevenLabs (premium) -> Kokoro (open, Apache-2.0) -> espeak-ng (always available, robotic).
Calibration: the chosen voice is measured once on a fixed passage and its speed set so it lands at 135-145 words
a minute. If the recorded voice runs past the runtime band, the run rewinds to the screenplay to trim words."""
from __future__ import annotations
import json, os, re, subprocess
from pathlib import Path

import requests

from ..core import ROOT, StageFailed, apply_fixes, cache_get, cache_key, cache_put, load_fixes, load_yaml, report_fixes, val

START = "Recording the voiceover, after measuring the voice's natural pace."
CAL_TEXT = ("A cliffhanger ends your episode just before an answer the listener wants. Name the question. "
            "Let something change. Then cut before anyone answers, and start the next episode on the answer. ") * 4
CAL_FILE = ROOT / ".cache" / "calibration.json"


def dur(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    return float(out.stdout.strip() or 0)


def tts_elevenlabs(text, out: Path, speed: float):
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    model = os.environ.get("ELEVENLABS_MODEL", "eleven_v4")
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}", timeout=180,
                      headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
                      json={"text": text, "model_id": model,
                            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": max(0.7, min(1.2, speed))}})
    r.raise_for_status()
    mp3 = out.with_suffix(".mp3"); mp3.write_bytes(r.content)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(out)], check=True)


def tts_kokoro(text, out: Path, speed: float):
    from kokoro import KPipeline
    import numpy as np, soundfile as sf
    pipe = KPipeline(lang_code="a")
    audio = np.concatenate([a for _, _, a in pipe(text, voice="af_heart", speed=speed)])
    sf.write(str(out), audio, 24000)


def tts_espeak(text, out: Path, speed: float):
    subprocess.run(["espeak-ng", "-v", "en-us+f3", "-s", str(int(150 * speed)), "-w", str(out), text], check=True)


ENGINES = [("elevenlabs", tts_elevenlabs, lambda: bool(os.environ.get("ELEVENLABS_API_KEY"))),
           ("kokoro", tts_kokoro, lambda: _has("kokoro")),
           ("espeak-ng", tts_espeak, lambda: subprocess.run(["which", "espeak-ng"], capture_output=True).returncode == 0)]


def _has(mod):
    try:
        __import__(mod); return True
    except Exception:
        return False


def pick_engine(ctx):
    want = ctx.tools.get("voice", "kokoro").split(":")[0]
    order = sorted(ENGINES, key=lambda e: 0 if e[0] == want else 1)
    for name, fn, ok in order:
        if ok():
            if name != want:
                ctx.log.emit("09_voice", "fallback", f"The {want} voice is not available here; using {name}.", {"wanted": want, "used": name})
            return name, fn
    raise StageFailed("No text-to-speech engine is available.")


def calibrate(ctx, name, fn) -> float:
    cal = json.loads(CAL_FILE.read_text()) if CAL_FILE.exists() else {}
    if name in cal:
        return cal[name]["speed"]
    lo, hi = val(ctx.brief["pace"]["wpm"])
    target = (lo + hi) / 2
    d = ctx.stage_dir("09_voice") / "calibration.wav"
    fn(CAL_TEXT, d, 1.0)
    natural = len(CAL_TEXT.split()) / dur(d) * 60
    speed = round(target / natural, 3)
    cal[name] = {"natural_wpm": round(natural, 1), "speed": speed, "target_wpm": target}
    CAL_FILE.parent.mkdir(parents=True, exist_ok=True)
    CAL_FILE.write_text(json.dumps(cal, indent=2))
    ctx.log.emit("09_voice", "decision", f"Calibrated {name}: natural pace {natural:.0f} words a minute; speed set to {speed} to land at {target:.0f}.",
                 cal[name])
    return speed


def run(ctx):
    sp = ctx.read_json("06_screenplay", "screenplay.json")
    route = ctx.read_json("03_route", "route.json")
    name, fn = pick_engine(ctx)
    try:
        return _record(ctx, sp, route, name, fn)
    except requests.HTTPError as e:      # e.g. the voice account ran out: fall back to the free local voice
        msg = ""
        try:
            msg = str((e.response.json().get("detail") or {}).get("status") or e.response.text[:120])
        except Exception:
            msg = str(e)[:120]
        for alt, afn, ok in ENGINES:
            if alt != name and ok():
                ctx.log.emit("09_voice", "fallback", f"The {name} voice failed ({msg}); recording with {alt} instead.",
                             {"wanted": name, "used": alt})
                return _record(ctx, sp, route, alt, afn)
        raise


def lexicon() -> list[dict]:
    """config/pronunciations.yaml: word fixes kept for every run. A person adds a line once and every later voice uses it."""
    data = load_yaml("pronunciations.yaml") if (ROOT / "config" / "pronunciations.yaml").exists() else {}
    return [{"from": str(k), "to": str(v)} for k, v in (data or {}).items()]


def _record(ctx, sp, route, name, fn):
    speed = calibrate(ctx, name, fn)
    d = ctx.stage_dir("09_voice")
    lines, total = [], 0.0
    run_fixes = load_fixes(ctx.run_dir, "voice")   # this run's notes win over the shared list for the same word
    fixes = run_fixes + [x for x in lexicon() if x["from"].lower() not in {f["from"].lower() for f in run_fixes}]
    counts = {}                                    # the script is unchanged; only the text sent to the voice changes
    for s in sp["scenes"]:
        text = apply_fixes(s.get("vo", "").strip(), fixes, counts)
        if not text:
            lines.append({"scene": s["id"], "file": None, "seconds": 1.5}); total += 1.5; continue
        key = cache_key("voice", name, speed, text)
        hit = cache_get(key, ".wav")
        out = d / f"scene_{s['id']:02d}.wav"
        if hit:
            out.write_bytes(hit.read_bytes())
            ctx.charge("09_voice", name, 0, 0, f"scene {s['id']}", cache_hit=True)
        else:
            fn(text, out, speed)
            cache_put(key, ".wav", out.read_bytes())
            price = ctx.prices.get("elevenlabs_per_1m_chars", 0) / 1e6 if name == "elevenlabs" else 0
            ctx.charge("09_voice", name, len(text), price, f"scene {s['id']}")
        sec = dur(out)
        lines.append({"scene": s["id"], "file": str(out.relative_to(ctx.run_dir)), "seconds": round(sec, 2)})
        total += sec + 0.35
    mine = {f["from"] for f in run_fixes}          # a shared word missing from this script is normal; a person's fix that matches nothing is not
    report_fixes(ctx, "09_voice", "voice", fixes, {k: v for k, v in counts.items() if v or k in mine})
    words = sum(len(s.get("vo", "").split()) for s in sp["scenes"])
    real_wpm = words / max(1, sum(l["seconds"] for l in lines if l["file"])) * 60
    ctx.write_json("09_voice", "voice.json", {"engine": name, "speed": speed, "lines": lines, "total_s": round(total, 1),
                                              "measured_wpm": round(real_wpm, 1)})
    lo, hi = route["runtime_s"]
    ctx.log.emit("09_voice", "artifact", f"Recorded {len(lines)} lines with {name}: {total:.0f} s at {real_wpm:.0f} words a minute.",
                 {"engine": name, "total_s": round(total, 1)})
    tol = float(((ctx.brief.get("format") or {}).get("runtime_tolerance") or {}).get("value", 0.15))
    limit = hi * (1 + tol)          # Dipti: soft bands, +/-15% is fine; never cut content abruptly
    if total > limit:
        over = total - limit
        raise StageFailed(f"The recorded voice runs {total:.0f} s, {over:.0f} s over the {limit:.0f} s limit (band {hi} s + {tol:.0%}).", rewind_to="06_screenplay",
                          detail={"over_s": round(over), "trim_words": int(over / 60 * real_wpm) + 10,
                                  "instruction": f"Cut about {int(over / 60 * real_wpm) + 10} words from the longest scenes; keep every step."})
