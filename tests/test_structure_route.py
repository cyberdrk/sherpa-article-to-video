import csv, importlib, json
from pathlib import Path

structure = importlib.import_module("agent.02_structure.run")
route = importlib.import_module("agent.03_route.run")
from agent.core import load_yaml, ROOT

HTML = (Path(__file__).parent / "fixtures" / "article.html").read_text()
RAW = {"html": HTML, "panels": [
    {"tablist": "Steps", "tab": "1 Name the question", "text": "Step 1 of 2 Name the question Say it in one sentence."},
    {"tablist": "Steps", "tab": "2 Let something change", "text": "Step 2 of 2 Let something change. Something in the scene must shift."}]}


def ir():
    return structure.parse(RAW)


def test_blocks_typed_and_numbered():
    b = ir()["blocks"]
    types = [x["type"] for x in b]
    assert types[0] == "title" and "summary" in types and "excerpt" in types and "step" in types
    assert [x["id"] for x in b] == [f"b{i:02d}" for i in range(1, len(b) + 1)]
    assert all(len(x["hash"]) == 10 for x in b)


def test_meta_and_stop():
    r = ir()
    assert r["meta"]["read_min"] == 12 and r["meta"]["topic"] == "write-your-episodes"
    assert not any("Up next" in x["text"] for x in r["blocks"])   # stops at 'Was this article helpful?'


def test_flags():
    b = ir()["blocks"]
    made = [x for x in b if x["flags"].get("illustrative")]
    assert any("$250" in x["text"] for x in made)
    assert any(x["flags"].get("disclaimer") for x in b)
    assert any(x["flags"].get("dated") for x in b)
    assert any(x["type"] == "excerpt" and x["flags"].get("sensitive") for x in b)


def test_only_unseen_step_panel_added():
    steps = [x for x in ir()["blocks"] if x["type"] == "step"]
    assert len(steps) == 2      # both panels kept: the static panel was consumed with the tablist


def test_routing_matches_inventory():
    routing = load_yaml("routing.yaml")
    rows = list(csv.DictReader(open(ROOT / "data" / "inventory.csv")))
    assert len(rows) == 58
    want = {"explainer": "explainer", "image only": "image_only", "two-part explainer": {"two_part", "long_chaptered"}}
    for r in rows:
        fmt, _ = route.route(r["slug"], int(r["read_min"]), routing)
        exp = want[r["format"]]
        assert fmt in (exp if isinstance(exp, set) else {exp}), (r["slug"], fmt, r["format"])


def test_runtime_band_by_module():
    routing = load_yaml("routing.yaml")
    assert route.runtime_band("explainer", "earn", 4, routing)[1] <= 210
    lo, hi = route.runtime_band("explainer", "learn-from-the-hits", 11, routing)
    assert hi > 300
    assert route.runtime_band("long_chaptered", "write-your-episodes", 12, routing) == [240, 420]


def test_short_reads_get_an_image_not_a_club():
    routing = load_yaml("routing.yaml")
    assert route.route("stay-safe", 2, routing)[0] == "image_only"
    assert route.route("who-helps-you", 3, routing)[0] == "explainer"
