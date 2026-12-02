"""Planted errors: the checker must catch every one. CI fails if one slips through."""
import copy, importlib
import pytest

from agent.core import load_yaml
checks = importlib.import_module("agent.07_verify.checks")
structure = importlib.import_module("agent.02_structure.run")
from tests.test_structure_route import RAW

BRIEF = load_yaml("brief.yaml")
IR = structure.parse(RAW)
B = {b["text"][:30]: b["id"] for b in IR["blocks"]}


def bid(prefix):
    return next(b["id"] for b in IR["blocks"] if b["text"].startswith(prefix))


ROUTE = {"runtime_s": [20, 240], "money_article": False}


def good():
    short, ex, step, made, disc = bid("A cliffhanger"), bid('"Sir'), bid("Step 2"), bid("Say your series"), bid("These figures")
    stat = bid("In our top shows")
    return {"chapters": [{"title": "The question", "scene": 2}, {"title": "The change", "scene": 3}],
            "scenes": [
                {"id": 1, "role": "hook", "vo": "Why do listeners press play on the next episode?", "on_screen": "Why press play?", "cites": [short]},
                {"id": 2, "role": "step", "vo": "Step one. Name the question the listener wants answered.", "on_screen": "Name the question", "cites": [short]},
                {"id": 3, "role": "step", "vo": "Step two. Let something change in the scene. Something must shift.", "on_screen": "Let something change", "cites": [step]},
                {"id": 4, "role": "example", "vo": "Hazel asks: \"Sir, would you like to get married?\" Then the episode cuts.", "on_screen": "A proposal, then silence", "cites": [ex]},
                {"id": 5, "role": "example", "vo": "Most episodes keep 97 to 99 of every 100 listeners.", "on_screen": "97 to 99 of 100 stay", "cites": [stat]},
                {"id": 6, "role": "example", "vo": "For example, say your series earns $250 in a month. Your share would be $30, for example. Your contract governs.", "on_screen": "A made-up example", "cites": [made, disc]},
                {"id": 7, "role": "end", "vo": "Open your draft and find your question.", "on_screen": "Try it tonight", "cites": []},
            ]}


def _padded(sp):
    for s in sp["scenes"][:5]:
        s.setdefault("pad_s", 6.0)   # real scenes have visuals and pauses; keeps the money example past 0:30
    return sp


def problems(sp):
    sp = _padded(sp)
    return {p["rule"] for p in checks.run_all(sp, IR, BRIEF, ROUTE)}


def test_good_screenplay_passes():
    assert problems(good()) == set()


def mutate(fn):
    sp = copy.deepcopy(good()); fn(sp); return sp


PLANTED = {
    "provenance": lambda sp: sp["scenes"][1].update(cites=[]),
    "quote_exact": lambda sp: sp["scenes"][3].update(vo='Hazel asks: "Would you marry me, sir?" Then it cuts.'),
    "number_in_cited_block": lambda sp: sp["scenes"][2].update(vo="Step two. Let something change in thirty seconds. Something must shift."),
    "range_collapsed": lambda sp: sp["scenes"][4].update(vo="Most episodes keep 97 of every 100 listeners.", on_screen="Most stay"),
    "illustrative_framing": lambda sp: sp["scenes"][5].update(vo="Your series earns $250 in a month. Your share is $30. Your contract governs."),
    "dated_specific": lambda sp: sp["scenes"][0].update(vo="The contest closes on December 22. Why do listeners press play?"),
    "disclaimer_carried": lambda sp: sp["scenes"][5].update(vo="For example, say your series earns $250. Your share would be $30, for example."),
    "redundancy": lambda sp: sp["scenes"][1].update(on_screen="name the question the listener wants answered"),
    "banned_word": lambda sp: sp["scenes"][0].update(vo="Here is the secret sauce of retention. Why press play?"),
    "on_screen_limit": lambda sp: sp["scenes"][0].update(on_screen="one two three four five six seven eight nine ten eleven twelve thirteen"),
    "sentence_length": lambda sp: sp["scenes"][2].update(vo="Step two is about letting something change in the scene so that the listener feels the floor move under the characters and wants to know more."),
    "greeting_opener": lambda sp: sp["scenes"][0].update(vo="Hello writers! Why do listeners press play?"),
    "first_step_time": lambda sp: sp["scenes"][0].update(vo=" ".join(["Listeners wonder."] * 40)),
    "chapters": lambda sp: sp.update(chapters=[]),
    "sensitive_read_aloud": lambda sp: sp["scenes"].insert(4, {"id": 9, "role": "example", "vo": "\"I remember these words when I killed his first wife's father.\"", "on_screen": "A threat", "cites": [bid('"I remember')]}),
    "money_in_opening": lambda sp: sp["scenes"][0].update(vo="Want to earn more money? Why do listeners press play?"),
}


@pytest.mark.parametrize("rule", sorted(PLANTED))
def test_planted_error_is_caught(rule):
    assert rule in problems(mutate(PLANTED[rule])), f"planted error '{rule}' slipped through"
