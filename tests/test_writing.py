"""The README, the note and the site text follow the writing rules (order, bold-led bullets, short sentences, no em dashes, no banned phrases)."""
import subprocess, sys
from pathlib import Path


def test_readme_and_note_follow_the_writing_rules():
    root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, str(root / "scripts" / "check_writing.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
