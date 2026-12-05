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
