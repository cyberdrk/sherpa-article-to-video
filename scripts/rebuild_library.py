"""Rebuild data/library.json from the committed runs. Reads only the run files.

Stage 13 writes the library on the build machine, but the workflow saves only runs/, so the file was
never saved after a run. This rebuilds it from what is saved: the article fingerprint in the fetch event,
the scorecard's edit distance, and the run's status. The latest finished run per article wins.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent.core import slug_from_url  # noqa: E402


def entry(run_dir):
    ev_f, st_f, sc_f = run_dir / "events.jsonl", run_dir / "status.json", run_dir / "package" / "scorecard.json"
    if not (ev_f.exists() and st_f.exists() and sc_f.exists()):
        return None
    if json.loads(st_f.read_text()).get("status") != "done":
        return None
    ev = [json.loads(l) for l in ev_f.read_text().splitlines() if l.strip()]
    url = next(((e.get("detail") or {}).get("url") for e in ev if e["type"] == "run_start" and (e.get("detail") or {}).get("url")), None)
    fetch = [e for e in ev if e["stage"] == "01_fetch" and (e.get("detail") or {}).get("hash")]
    if not url or not fetch:
        return None
    sc = json.loads(sc_f.read_text())
    return slug_from_url(url), {"run": run_dir.name, "source_hash": fetch[-1]["detail"]["hash"],
                                "fetched_at": fetch[-1]["ts"], "edit_distance": sc.get("edit_distance"),
                                "finished_at": ev[-1]["ts"]}


def main():
    lib = {}
    for d in sorted((ROOT / "runs").iterdir()):
        if d.is_dir() and (e := entry(d)):
            slug, rec = e
            if slug not in lib or rec["finished_at"] > lib[slug]["finished_at"]:
                lib[slug] = rec
    (ROOT / "data" / "library.json").write_text(json.dumps(lib, indent=2) + "\n")
    print(f"library: {len(lib)} articles")


if __name__ == "__main__":
    main()
