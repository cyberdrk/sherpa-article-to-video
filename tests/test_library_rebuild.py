"""The library file is rebuilt from the saved runs, so every finished sample keeps its article fingerprint."""
import importlib.util
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("rebuild_library", ROOT / "scripts" / "rebuild_library.py")
lib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)


def test_every_sample_has_a_library_entry_with_a_fingerprint():
    samples = [s["run"] for s in yaml.safe_load((ROOT / "config" / "samples.yaml").read_text()) if s.get("run")]
    for run in samples:
        e = lib.entry(ROOT / "runs" / run)
        assert e, f"{run} has no library entry"
        assert len(e[1]["source_hash"]) == 16
