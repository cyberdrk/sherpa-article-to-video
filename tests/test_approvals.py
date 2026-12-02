"""Human approval gates (Balaji, 3 Dec): a run pauses before the paid stages until a person approves."""
import json
from agent import orchestrator as orch


class FakeCtx:
    def __init__(self, tmp, brief, route=None):
        self.run_dir = tmp
        self.brief = brief
        self._route = route or {}

    def read_json(self, stage, name):
        if stage == "03_route":
            return self._route
        raise FileNotFoundError


BRIEF = {"approvals": {"mode": {"value": "required"}, "gates": [
    {"id": "script_and_storyboard", "before": "08b_capture"},
    {"id": "money_facts", "before": "08b_capture", "when": "money_article"}]}}


def test_gates_off_in_auto_mode(tmp_path, monkeypatch):
    monkeypatch.setenv("APPROVALS", "auto")
    assert orch._gates(FakeCtx(tmp_path, BRIEF)) == []


def test_money_gate_only_for_money_articles(tmp_path, monkeypatch):
    monkeypatch.delenv("APPROVALS", raising=False)
    g = BRIEF["approvals"]["gates"][1]
    assert orch._gate_applies(FakeCtx(tmp_path, BRIEF, {"money_article": True}), g)
    assert not orch._gate_applies(FakeCtx(tmp_path, BRIEF, {"money_article": False}), g)


def test_approve_writes_a_record(tmp_path, monkeypatch):
    import agent.core as core
    monkeypatch.setattr(core, "ROOT", tmp_path)
    f = orch.approve("r_x", "script_and_storyboard", approved=False, note="scene 3 too long")
    rec = json.loads(f.read_text())
    assert rec["approved"] is False and rec["note"] == "scene 3 too long"


def test_only_factual_sentences_are_scored():
    import importlib
    v = importlib.import_module("agent.07_verify.run")
    assert not v._is_claim("Say it in one sentence.")
    assert not v._is_claim("What does the listener want to know?")
    assert v._is_claim("Most episodes keep 97 to 99 of every 100 listeners.")


def test_step_labels_in_words_are_not_statistics():
    import importlib
    c = importlib.import_module("agent.07_verify.checks")
    assert c.numbers_in("Step two of four: let something change.") == set()


def test_approval_event_type_is_allowed(tmp_path):
    from agent.events import EventLog
    log = EventLog(tmp_path, "r_t")
    assert log.emit("orchestrator", "approval_requested", "Waiting for a person.")["type"] == "approval_requested"
