"""One door to every model, in two modes.

api:      calls the provider with a key from the environment.
handoff:  writes the request to runs/<id>/handoff/<key>.request.json and reads <key>.response.json.
          The build session fills responses during development. Both modes pass the same gates,
          and every output records which mode produced it.
Responses are cached by a hash of the request, so a re-run never pays twice for the same question.
"""
from __future__ import annotations
import json, os, re, time
from pathlib import Path

import requests

from .core import ROOT, cache_key, load_yaml


class HandoffPending(Exception):
    pass


def _model(provider: str) -> str:
    env = {"anthropic": "ANTHROPIC_MODEL", "anthropic_review": "ANTHROPIC_REVIEW_MODEL",
           "openai": "OPENAI_MODEL", "google": "GOOGLE_MODEL"}[provider]
    return os.environ.get(env) or load_yaml("models.yaml")[provider]


def _check(r):
    """Raise with the provider's own error message. Never includes the request, so never a key."""
    if r.ok:
        return
    try:
        e = r.json().get("error")
        msg = e.get("message", "") if isinstance(e, dict) else str(e or "")
    except Exception:
        msg = r.text[:200]
    raise requests.HTTPError(f"HTTP {r.status_code}: {msg[:200]}", response=r)


def _call_anthropic(system, user, max_tokens, model=None):
    r = requests.post("https://api.anthropic.com/v1/messages", timeout=300, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
        "content-type": "application/json"},
        json={"model": model or _model("anthropic"), "max_tokens": max_tokens, "system": system,
              "messages": [{"role": "user", "content": user}]})
    _check(r)
    j = r.json()
    return "".join(b.get("text", "") for b in j["content"]), j.get("usage", {})


def _call_openai(system, user, max_tokens):
    r = requests.post("https://api.openai.com/v1/chat/completions", timeout=300, headers={
        "authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
        json={"model": _model("openai"), "max_completion_tokens": max_tokens,
              "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    _check(r)
    j = r.json()
    u = j.get("usage", {})
    return j["choices"][0]["message"]["content"], {"input_tokens": u.get("prompt_tokens"), "output_tokens": u.get("completion_tokens")}


def _call_google(system, user, max_tokens):
    m = _model("google")
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                      params={"key": os.environ["GOOGLE_API_KEY"]}, timeout=300,
                      json={"systemInstruction": {"parts": [{"text": system}]},
                            "contents": [{"role": "user", "parts": [{"text": user}]}],
                            "generationConfig": {"maxOutputTokens": max_tokens}})
    _check(r)
    j = r.json()
    text = "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"])
    u = j.get("usageMetadata", {})
    return text, {"input_tokens": u.get("promptTokenCount"), "output_tokens": u.get("candidatesTokenCount")}


def _call_anthropic_review(system, user, max_tokens):
    return _call_anthropic(system, user, max_tokens, model=_model("anthropic_review"))


CALL = {"anthropic": _call_anthropic, "anthropic_review": _call_anthropic_review,
        "openai": _call_openai, "google": _call_google}
KEYS = {"anthropic": "ANTHROPIC_API_KEY", "anthropic_review": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY", "google": "GOOGLE_API_KEY"}


def available(provider: str) -> bool:
    return bool(os.environ.get(KEYS[provider]))


def ask(ctx, stage: str, role: str, system: str, user: str, provider: str = "anthropic",
        max_tokens: int = 8000, want_json: bool = True, require: tuple = ()):
    """Returns parsed JSON (want_json) or text. Records cost and mode."""
    key = cache_key(provider, _model(provider), system, user)
    hdir = ctx.run_dir / "handoff"
    shared = ROOT / ".cache" / "llm"
    for d in (hdir, shared):
        p = d / f"{key}.response.json"
        if p.exists():
            cached = _parse(p.read_text(encoding="utf-8"), want_json)
            if require and not (isinstance(cached, dict) and all(cached.get(k) for k in require)):
                p.unlink()          # a cut-off answer was cached once; never reuse it
                continue
            ctx.log.emit(stage, "cache_hit", f"Reused an earlier answer for {role}.", {"key": key, "provider": provider})
            return cached
    mode = ctx.model_mode
    if mode == "api" and not available(provider):
        mode = "handoff"
    if mode == "handoff":
        hdir.mkdir(parents=True, exist_ok=True)
        (hdir / f"{key}.request.json").write_text(json.dumps(
            {"stage": stage, "role": role, "provider": provider, "model": _model(provider),
             "system": system, "user": user, "want_json": want_json}, ensure_ascii=False, indent=1), encoding="utf-8")
        raise HandoffPending(f"{stage}/{role}: waiting for a handoff answer ({key}).")
    t0 = time.time()
    text, usage = CALL[provider](system, user, max_tokens)
    pr = load_yaml("prices.yaml")
    tin = usage.get("input_tokens") or len(system + user) / 4
    tout = usage.get("output_tokens") or len(text) / 4
    usd = tin / 1e6 * pr[f"{provider}_in_per_mtok"] + tout / 1e6 * pr[f"{provider}_out_per_mtok"]
    ctx.charge(stage, f"{provider}:{_model(provider)}", 1, usd, role)
    if want_json:
        try:
            parsed = _parse(text, True)
            if require and not (isinstance(parsed, dict) and all(parsed.get(k) for k in require)):
                raise ValueError(f"the answer was cut off or is missing {', '.join(require)}; be more concise")
        except ValueError as err:   # json.JSONDecodeError is a ValueError
            ctx.log.emit(stage, "repair", f"{role}: the answer was not valid JSON ({str(err)[:80]}). Asking again.")
            fix_user = (user + "\n\nYour previous reply was not valid JSON (" + str(err)[:200] +
                        "). Reply again with valid JSON only: double-quoted keys and strings, no comments, no trailing commas.")
            text, usage2 = CALL[provider](system, fix_user, max_tokens)
            tout2 = usage2.get("output_tokens") or len(text) / 4
            ctx.charge(stage, f"{provider}:{_model(provider)}", 1, tout2 / 1e6 * pr[f"{provider}_out_per_mtok"], role + " (re-ask)")
            parsed = _parse(text, True)      # raises if still broken: the orchestrator holds with the reason
            if require and not (isinstance(parsed, dict) and all(parsed.get(k) for k in require)):
                raise ValueError(f"the answer is still missing {', '.join(require)}")
    shared.mkdir(parents=True, exist_ok=True)
    (shared / f"{key}.response.json").write_text(text, encoding="utf-8")
    ctx.log.emit(stage, "artifact", f"{role}: answer from {provider} in {time.time() - t0:.0f} s.",
                 {"provider": provider, "model": _model(provider), "key": key, "max_tokens": max_tokens,
                  "tokens_in": tin, "tokens_out": tout}, cost_usd=usd)
    return _parse(text, want_json)


def _parse(text: str, want_json: bool):
    if not want_json:
        return text
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1)
    start = min([i for i in (t.find("{"), t.find("[")) if i >= 0], default=0)
    t = t[start:]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        try:
            from json_repair import repair_json   # fixes unquoted keys, trailing commas, stray quotes
            return json.loads(repair_json(t))
        except ImportError:
            raise

