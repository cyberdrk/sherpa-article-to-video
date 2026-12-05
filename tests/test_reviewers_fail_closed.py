"""A reviewer that cannot run must never count as agreement."""
import importlib, types
import pytest
from agent.core import Hold

verify = importlib.import_module("agent.07_verify.run")


class Log:
    def __init__(self): self.events = []
    def emit(self, stage, typ, say, detail=None, **k): self.events.append((typ, say))


def ctx_with(reviewers):
    sp = {"scenes": [{"id": 1, "role": "step", "vo": "Gold contracts start at fifty thousand words.", "cites": ["b1"]}]}
    ir = {"blocks": [{"id": "b1", "text": "Gold contracts start at 50,000 words."}]}
    files = {("06_screenplay", "screenplay.json"): sp, ("02_structure", "article_ir.json"): ir,
             ("03_route", "route.json"): {"runtime_s": [180, 240]}}
    out = {}
    return types.SimpleNamespace(read_json=lambda st, f: files[(st, f)], write_json=lambda st, f, d: out.update({f: d}),
                                 thresholds={"local_checker_supported_min_share": 0.8}, brief={}, log=Log(),
                                 tools={"reviewers": reviewers}, out=out)


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(verify.checks, "run_all", lambda *a: [])
    monkeypatch.setattr(verify.local_checker, "check", lambda pairs: {"model": "none", "results": []})


def test_failed_outside_reviewers_fall_back_to_last_resort(monkeypatch):
    def ask(ctx, stage, role, system, user, provider="anthropic", **k):
        if provider in ("google", "openai"):
            raise RuntimeError("HTTP 429: no credits")
        return {"verdicts": [{"n": 1, "same": True, "quote": "50,000 words"}]}
    monkeypatch.setattr(verify.llm, "ask", ask)
    c = ctx_with(["google:gemini", "openai:gpt"])
    try:
        verify.run(c)
    except Exception:
        pass   # later layers may need more context; the reviewer layer is what we test
    says = " ".join(s for _, s in c.log.events)
    assert "agrees" not in says.split("anthropic_review")[0]   # no outside reviewer is counted as agreeing
    assert "could not run" in says and "anthropic_review" in says


def test_no_reviewer_at_all_holds(monkeypatch):
    def ask(*a, **k):
        raise RuntimeError("HTTP 429: no credits")
    monkeypatch.setattr(verify.llm, "ask", ask)
    with pytest.raises(Hold):
        verify.run(ctx_with(["google:gemini", "openai:gpt"]))


def test_require_independent_review_holds_on_fallback_only(monkeypatch):
    def ask(ctx, stage, role, system, user, provider="anthropic", **k):
        if provider in ("google", "openai"):
            raise RuntimeError("HTTP 429: no credits")
        return {"verdicts": [{"n": 1, "same": True, "quote": "50,000 words"}]}
    monkeypatch.setattr(verify.llm, "ask", ask)
    c = ctx_with(["google:gemini", "openai:gpt"])
    c.brief = {"truth": {"require_independent_review": {"value": True}}}
    with pytest.raises(Hold):
        verify.run(c)
