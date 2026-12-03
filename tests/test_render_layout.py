"""On-screen text is only split, never changed: numbers and sentences stay whole."""
import importlib
r = importlib.import_module("agent.10_render.run")


def test_numbers_never_split():
    assert r.items("Approved, ongoing, 50,000+ words, not signed with another platform") == \
        ["Approved", "ongoing", "50,000+ words", "not signed with another platform"]


def test_sentences_are_not_lists():
    assert r.items("Language first. Then type, speak, or upload.") == ["Language first. Then type, speak, or upload."]


def test_step_label_not_repeated():
    assert r.items("STEP 1 · The listener's question\nin one line") == ["The listener's question", "in one line"]


def test_every_word_kept():
    t = "Home · Series page · Editor"
    assert " ".join(r.items(t)).split() == [w for w in t.split() if w != "·"]
