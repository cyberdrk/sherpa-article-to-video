"""Stage 11, master and checks. Owner: code. Loudness to -14 LUFS (two passes), captions and chapters from the
timed script, and our own audio transcribed and compared with the script when a speech-to-text model is present."""
from __future__ import annotations
import json, re, subprocess

from ..core import apply_fixes, load_fixes, report_fixes, val

START = "Mastering sound to -14 LUFS, writing captions and chapters, and checking the voice against the script."


def loudnorm(src, dst, target, tp):
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rfind("{"):probe.rfind("}") + 1])
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ar", "48000", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", str(dst)], check=True)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(dst), "-af", f"loudnorm=I={target}:TP={tp}:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    j = json.loads(out[out.rfind("{"):out.rfind("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])


def ts(s):
    h, m = int(s // 3600), int(s % 3600 // 60)
    return f"{h:02d}:{m:02d}:{s % 60:06.3f}".replace(".", ",")


def captions(sb, fixes=(), counts=None):
    out, n = [], 1
    for f in sb["frames"]:
        words = apply_fixes(f.get("vo") or "", list(fixes), counts).split()
        if not words:
            continue
        start, dur = f["render_start_s"] + 0.15, f["render_duration_s"] - 0.35
        chunks = [words[i:i + 9] for i in range(0, len(words), 9)]
        for k, c in enumerate(chunks):
            a = start + dur * k / len(chunks); b = start + dur * (k + 1) / len(chunks)
            out.append(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(c)}\n"); n += 1
    return "\n".join(out)


def chapters(sb):
    lines, seen = [], set()
    for f in sb["frames"]:
        ch = f.get("chapter") or ""
        if ch and ch not in seen:
            seen.add(ch); s = int(f["render_start_s"])
            lines.append(f"{s // 60}:{s % 60:02d} {ch}")
    if lines and not lines[0].startswith("0:00"):
        lines.insert(0, "0:00 Start")
    return "\n".join(lines)


def run(ctx):
    sb = ctx.read_json("08_storyboard", "storyboard.json")
    d = ctx.stage_dir("11_master")
    target, tp = val(ctx.brief["sound"]["loudness_lufs"]), val(ctx.brief["sound"]["true_peak_dbtp"])
    i, peak = loudnorm(ctx.run_dir / "10_render" / "video_raw.mp4", d / "video.mp4", target, tp)
    ok = abs(i - target) <= ctx.thresholds["loudness_tolerance_lu"] and peak <= tp + 0.5
    ctx.log.emit("11_master", "check_pass" if ok else "check_fail", f"Loudness {i:.1f} LUFS, true peak {peak:.1f} dB (target {target}, {tp}).",
                 {"lufs": i, "true_peak": peak})
    cfix, ccount = load_fixes(ctx.run_dir, "captions"), {}
    (d / "captions.srt").write_text(captions(sb, cfix, ccount), encoding="utf-8")
    report_fixes(ctx, "11_master", "caption", cfix, ccount)
    (d / "chapters.txt").write_text(chapters(sb), encoding="utf-8")
    report = {"lufs": i, "true_peak": peak, "asr": "not run"}
    try:
        from faster_whisper import WhisperModel
        import jiwer
        m = WhisperModel("small.en", compute_type="int8")
        # Decode with FFmpeg: newer PyAV releases dropped an argument faster-whisper passes, which
        # stopped this check on every run before 5 Dec.
        import numpy as np
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(d / "video.mp4"), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0)
        heard = " ".join(s.text for s in segs)
        script = " ".join(f.get("vo") or "" for f in sb["frames"])
        clean = lambda t: re.sub(r"[^a-z0-9 ]", " ", t.lower())
        wer = jiwer.wer(clean(script), clean(heard))
        report.update(asr="faster-whisper small.en", word_error=round(wer, 3))
        ctx.log.emit("11_master", "check_pass" if wer <= ctx.thresholds["overall_word_error_max"] else "check_fail",
                     f"Transcribed our own audio: word error {wer:.1%} against the script.", {"wer": wer})
    except Exception as e:
        ctx.log.emit("11_master", "fallback", f"Speech-to-text check not run here ({type(e).__name__}: {str(e)[:140]}).")
    ctx.write_json("11_master", "master.json", report)
