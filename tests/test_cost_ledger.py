"""The cost ledger survives a pause, so the run cap counts the whole run."""
import json
import types
from agent.orchestrator import load_ledger


def test_ledger_reloads_after_a_pause(tmp_path):
    (tmp_path / "cost.json").write_text(json.dumps([{"stage": "06_screenplay", "usd": 3.5}]))
    ctx = types.SimpleNamespace(run_dir=tmp_path, cost=[])
    load_ledger(ctx)
    assert sum(c["usd"] for c in ctx.cost) == 3.5


def test_ledger_is_not_loaded_twice(tmp_path):
    (tmp_path / "cost.json").write_text(json.dumps([{"usd": 1.0}]))
    ctx = types.SimpleNamespace(run_dir=tmp_path, cost=[{"usd": 2.0}])
    load_ledger(ctx)
    assert len(ctx.cost) == 1


def test_hold_issue_creates_label_and_falls_back_without_assignee(tmp_path, monkeypatch):
    """A hold opens an issue: the label is created first, and a bad assignee does not stop it."""
    from agent import orchestrator
    calls, events = [], []

    class R:
        def __init__(self, code, out="", err=""):
            self.returncode, self.stdout, self.stderr = code, out, err

    def run(cmd, **k):
        calls.append(cmd)
        if cmd[:3] == ["gh", "issue", "create"] and "--assignee" in cmd:
            return R(1, err="could not assign")
        return R(0, out="https://github.com/x/y/issues/1")
    monkeypatch.setattr(orchestrator.subprocess, "run", run)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    ctx = types.SimpleNamespace(run_id="r1", url="https://x/a", slug="a", brief={"owner_content": "someone"},
                                log=types.SimpleNamespace(emit=lambda *a, **k: events.append(a)))
    orchestrator._open_issue(ctx, "checks failed")
    assert calls[0][:3] == ["gh", "label", "create"]
    assert "--assignee" not in calls[-1]
    assert any("Opened a GitHub issue" in e[2] for e in events)
