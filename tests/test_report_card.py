"""The report card's grading rules behave correctly at their boundaries."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("report_card", Path(__file__).resolve().parent.parent / "scripts" / "report_card.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)


def test_length_inside_band_passes():
    assert rc.grade_length(200, [180, 240], 0.15)[0] == "Pass"


def test_length_inside_tolerance_passes_and_says_so():
    st, why = rc.grade_length(270, [180, 240], 0.15)
    assert st == "Pass" and "over the band" in why


def test_length_outside_tolerance_fails():
    assert rc.grade_length(300, [180, 240], 0.15)[0] == "Fail"


def test_range_partial_within_slack():
    assert rc.grade_range(140, 135, 145, 10) == "Pass"
    assert rc.grade_range(154, 135, 145, 10) == "Partial"
    assert rc.grade_range(160, 135, 145, 10) == "Fail"


def test_at_most_and_at_least():
    assert rc.grade_at_most(9.0, 9, 12) == "Pass" and rc.grade_at_most(11, 9, 12) == "Partial" and rc.grade_at_most(13, 9, 12) == "Fail"
    assert rc.grade_at_least(0.9, 0.9, 0.75) == "Pass" and rc.grade_at_least(0.8, 0.9, 0.75) == "Partial" and rc.grade_at_least(0.7, 0.9, 0.75) == "Fail"


def test_renderer_read_set_is_pinned():
    """If the renderer starts reading camera, transition or sfx, this fails and the report card rows must change too."""
    assert rc.render_read_set() == ["chapter", "duration_s", "highlight", "image", "on_screen", "render_duration_s",
                                    "render_start_s", "scene", "scene_type", "screen", "vo"]
