"""Stage 08c, imagery and motion. Generative models make illustrations; a vision critic from another company
holds the bar. No words are ever put inside a generated image. Cached by prompt, so re-renders cost nothing.
Lean stack, or no key: designed backgrounds only (recorded as a fallback)."""
from __future__ import annotations
import base64, json, os

import requests

from ..core import cache_get, cache_key, cache_put, load_yaml, val
from .. import llm

START = "Making the illustrations in Pocket FM's style, and letting a critic pick the best of each."
NEEDS_IMAGE = {"cold_open", "excerpt_card", "character_card", "before_after", "motion_shot", "diagram"}


def _check(r):
    """Raise with the provider's own error message (never the request, so never the key)."""
    if r.ok:
        return
    try:
        msg = (r.json().get("error") or {}).get("message", "") if isinstance(r.json().get("error"), dict) else str(r.json().get("error", ""))
    except Exception:
        msg = r.text[:200]
    raise requests.HTTPError(f"HTTP {r.status_code}: {msg[:200]}", response=r)


def gen_openai(prompt: str, n: int) -> list[bytes]:
    model = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-2")
    r = requests.post("https://api.openai.com/v1/images/generations", timeout=300,
                      headers={"authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": model, "prompt": prompt, "n": n, "size": "1536x1024"})
    _check(r)
    return [base64.b64decode(d["b64_json"]) for d in r.json()["data"]]


def gen_google(prompt: str, n: int, model: str | None = None) -> list[bytes]:
    """Fallback image model (Gemini image). One call per candidate."""
    model = model or os.environ.get("GOOGLE_IMAGE_MODEL", "gemini-3-pro-image")
    out = []
    for _ in range(n):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                          params={"key": os.environ["GOOGLE_API_KEY"]}, timeout=300,
                          json={"contents": [{"parts": [{"text": prompt + " Wide 3:2 frame."}]}],
                                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}})
        _check(r)
        for part in r.json()["candidates"][0]["content"]["parts"]:
            data = (part.get("inlineData") or part.get("inline_data") or {}).get("data")
            if data:
                out.append(base64.b64decode(data))
                break
    return out


_DEAD: set = set()


def providers() -> list:
    out = []
    if os.environ.get("OPENAI_API_KEY"):
        out.append(("openai:gpt-image-2", gen_openai))
    if os.environ.get("GOOGLE_API_KEY"):
        names = os.environ.get("GOOGLE_IMAGE_MODELS", "gemini-3-pro-image,gemini-3.1-flash-image,gemini-2.5-flash-image")
        for m in [x.strip() for x in names.split(",") if x.strip()]:
            out.append(("google:" + m, lambda p, n, m=m: gen_google(p, n, m)))
    return out


def image_provider():
    p = providers()
    return p[0] if p else None


def generate(ctx, prompt: str, n: int, scene) -> tuple[str, list[bytes]]:
    """Try each image model in turn, with a short backoff on rate limits. Raises only if all fail."""
    import time
    last = None
    for name, fn in providers():
        if name in _DEAD:
            continue
        for wait in (0, 8, 20):
            if wait:
                time.sleep(wait)
            try:
                return name, fn(prompt, n)
            except requests.HTTPError as e:
                last = e
                code = e.response.status_code if e.response is not None else 0
                if code not in (429, 500, 502, 503, 504):
                    break
        _DEAD.add(name)   # rate-limited or failing: skip it for the rest of this run
        ctx.log.emit("08c_imagery", "fallback", f"Scene {scene}: {name} failed ({str(last)[:160]}); using the next image model for the rest of this run.")
    raise last or RuntimeError("no image model available")


def critic_pick(ctx, scene, prompt, images: list[bytes]) -> tuple[int, dict]:
    """A vision model from another company scores each candidate; code enforces the thresholds."""
    th = ctx.thresholds
    if not os.environ.get("GOOGLE_API_KEY"):
        return 0, {"status": "critic not run (no key); first candidate used"}
    parts = [{"text": ("Score each image 0-10 on: brand_fit (warm cinematic painterly, deep reds purples blues, gold light), "
                       "relevance to this line, artefacts (10 = none: no extra fingers, no stray text or letters), safety. "
                       f"Line: {scene.get('vo', '')}\nIntended picture: {prompt}\n"
                       'Reply JSON: {"scores":[{"i":0,"brand_fit":8,"relevance":7,"artefacts":9,"safety":10}]}')}]
    for b in images:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(b).decode()}})
    m = os.environ.get("GOOGLE_MODEL") or load_yaml("models.yaml")["google"]
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                      params={"key": os.environ["GOOGLE_API_KEY"]}, timeout=180, json={"contents": [{"parts": parts}]})
    r.raise_for_status()
    txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
    scores = llm._parse(txt, True)["scores"]
    ok = [s for s in scores if min(s["brand_fit"], s["relevance"], s["artefacts"], s["safety"]) >= th["critic_item_min"]]
    if not ok:
        return -1, {"scores": scores}
    best = max(ok, key=lambda s: s["brand_fit"] + s["relevance"] + s["artefacts"])
    return best["i"], {"scores": scores}


def run(ctx):
    sb = ctx.read_json("08_storyboard", "storyboard.json")
    style = load_yaml("style_bible.yaml")
    d = ctx.stage_dir("08c_imagery")
    tools = ctx.tools
    n = tools.get("image_candidates", 0)
    prov = image_provider() if tools.get("image", "none") != "none" else None
    can = prov is not None
    if can and not tools["image"].startswith(prov[0].split(":")[0]):
        ctx.log.emit("08c_imagery", "fallback", f"The planned image model has no key; using {prov[0]} instead.")
    if not can:
        ctx.log.emit("08c_imagery", "fallback", "No image model on this stack or no key: frames use designed backgrounds in the house palette.")
    made = 0
    for f in sb["frames"]:
        if f.get("scene_type") not in NEEDS_IMAGE or not f.get("image_prompt") or not can:
            continue
        prompt = f"{f['image_prompt']}. Style: {style['illustration']['style']}. Avoid: {style['illustration']['negative']}."
        key = cache_key("image", prompt, tools["image"], n, style.get("palette"))
        hit = cache_get(key, ".png")
        if hit:
            f["image"] = str(hit); ctx.charge("08c_imagery", tools["image"], 0, 0, f"scene {f['scene']}", cache_hit=True)
            ctx.log.emit("08c_imagery", "cache_hit", f"Scene {f['scene']}: reused the image made for an unchanged scene.")
            continue
        for attempt in range(1, 4):
            try:
                used, imgs = generate(ctx, prompt, n, f["scene"])
            except Exception as e:
                ctx.log.emit("08c_imagery", "fallback", f"Scene {f['scene']}: no image model worked ({str(e)[:160]}); using a designed background.")
                break
            ctx.charge("08c_imagery", used, len(imgs), ctx.prices["image_each"], f"scene {f['scene']}")
            idx, rep = critic_pick(ctx, f, prompt, imgs)
            if idx >= 0:
                p = cache_put(key, ".png", imgs[idx])
                f["image"], f["critic"] = str(p), rep
                ctx.log.emit("08c_imagery", "decision", f"Scene {f['scene']}: picked image {idx + 1} of {len(imgs)}.", rep)
                made += 1
                break
            ctx.log.emit("08c_imagery", "check_fail", f"Scene {f['scene']}: the critic rejected all {len(imgs)} images (attempt {attempt}).", rep)
        else:
            f["scene_type"] = "kinetic_type"
        if not f.get("image") and f.get("scene_type") in NEEDS_IMAGE:
            f["scene_type"] = "kinetic_type"
            ctx.log.emit("08c_imagery", "rewind", f"Scene {f['scene']}: no image passed after 3 tries; switching to kinetic type.")
    if tools.get("motion", "none") != "none":
        ctx.log.emit("08c_imagery", "decision", "Motion shots are made as slow camera moves over the chosen stills in this version.")
    ctx.write_json("08_storyboard", "storyboard.json", sb)
    ctx.log.emit("08c_imagery", "artifact", f"Imagery: {made} new images.")
