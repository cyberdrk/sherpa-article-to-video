"""The voice fallback needs torch below 2.16 (issue #2). Every run-like workflow must apply the pins."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_constraints_pin_torch_below_2_16():
    lines = [l.strip() for l in (ROOT / "constraints.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
    assert "torch<2.16" in lines
    assert "thinc<9" in lines


def test_run_workflows_use_the_constraints():
    for name in ["run", "gate", "learn", "smoke"]:
        text = (ROOT / ".github" / "workflows" / f"{name}.yml").read_text()
        assert "PIP_CONSTRAINT: constraints.txt" in text, name
