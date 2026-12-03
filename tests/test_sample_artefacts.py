"""Audit the five published samples. These tests read committed files only; they can never change an output."""
import hashlib
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = [s for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text()) if s.get("run")]


def load(run, *parts):
    return json.loads((ROOT / "runs" / run).joinpath(*parts).read_text())


@pytest.mark.parametrize("s", SAMPLES, ids=lambda s: s["run"])
def test_every_scene_cites_the_article(s):
    sp = load(s["run"], "package", "screenplay.json")
    assert all(sc.get("cites") or sc.get("role") in ("end", "cta") for sc in sp["scenes"])


@pytest.mark.parametrize("s", SAMPLES, ids=lambda s: s["run"])
def test_every_storyboard_frame_maps_to_a_scene(s):
    sp = load(s["run"], "package", "screenplay.json")
    sb = load(s["run"], "package", "storyboard.json")
    ids = {sc["id"] for sc in sp["scenes"]}
    assert sb["frames"] and all(f["scene"] in ids for f in sb["frames"])


@pytest.mark.parametrize("s", SAMPLES, ids=lambda s: s["run"])
def test_published_script_is_the_checked_script(s):
    assert load(s["run"], "package", "screenplay.json") == load(s["run"], "06_screenplay", "screenplay.json")


@pytest.mark.parametrize("s", SAMPLES, ids=lambda s: s["run"])
def test_approvals_match_the_exact_script(s):
    d = ROOT / "runs" / s["run"]
    sha = hashlib.sha256((d / "06_screenplay" / "screenplay.json").read_bytes()).hexdigest()[:16]
    gates = {json.loads(f.read_text())["gate"]: json.loads(f.read_text()) for f in (d / "approvals").glob("*.json")}
    assert {"script_and_storyboard", "final_cut"} <= set(gates)
    for g in gates.values():
        assert g["approved"] and g["script_sha"] == sha


@pytest.mark.parametrize("s", SAMPLES, ids=lambda s: s["run"])
def test_package_is_complete(s):
    pk = ROOT / "runs" / s["run"] / "package"
    for f in ("video.mp4", "captions.srt", "chapters.txt", "screenplay.md", "storyboard.html", "scorecard.json"):
        assert (pk / f).exists(), f


def test_report_cards_match_the_run_files():
    import importlib.util
    spec = importlib.util.spec_from_file_location("report_card", ROOT / "scripts" / "report_card.py")
    rc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rc)
    committed = {c["run"]: c for c in json.loads((ROOT / "reports" / "report_cards.json").read_text())}
    for s in SAMPLES:
        fresh = rc.card(s, committed.get(s["run"]))
        old = committed[s["run"]]
        assert fresh["sections"] == old["sections"] and fresh["process"] == old["process"], s["run"]
