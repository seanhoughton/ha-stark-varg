"""Commit based release notes and SemVer precedence."""

import runpy
from pathlib import Path

module = runpy.run_path(str(Path(__file__).parents[1] / ".github/notes.py"))
notes, bump = module["notes"], module["bump"]


def test_groups():
    messages = [
        "fix(api): handle timeout",
        "feat: add charger",
        "chore: prepare v0.2.0",
        "ci: publish",
    ]
    assert (
        notes(messages)
        == "## Features\n\n- add charger\n\n## Fixes\n\n- handle timeout\n\n## Other changes\n\n- publish"
    )
    assert bump(messages) == "minor"
    assert bump(["fix: correct title"]) == "patch"


def test_breaking():
    messages = [
        "feat: phone battery",
        "fix(api)!: change schema",
        "feat: change action\n\nBREAKING CHANGE: replace old action",
    ]
    assert bump(messages) == "major"
    assert "## Breaking changes" in notes(messages)
    assert "replace old action" in notes(messages)
