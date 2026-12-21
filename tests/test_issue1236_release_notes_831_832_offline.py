#
#   test_issue1236_release_notes_831_832_offline.py
#
#   Offline ratchet for #1236: RELEASE_NOTES_v4.13.1 must not promise #831/#832 4.14.0 helpers.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_RELEASE_NOTES = _REPO_ROOT / "RELEASE_NOTES_v4.13.1.md"

_FORBIDDEN = (
    "methods are planned for 4.14.0",
    "planned for 4.14.0",
)

_REQUIRED = (
    "no dedicated example-audio Operations API in 4.14.0",
    "No Operations helper sets those row fields in 4.14.0",
)


def test_release_notes_831_832_no_false_4140_helper_promises():
    text = _RELEASE_NOTES.read_text(encoding="utf-8")
    for frag in _FORBIDDEN:
        assert frag not in text, (
            "RELEASE_NOTES_v4.13.1.md must not contain stale 4.14.0 helper promise: "
            f"{frag!r} (#1236)"
        )
    for frag in _REQUIRED:
        assert frag in text, (
            "RELEASE_NOTES_v4.13.1.md is missing required #1236 contract fragment: "
            f"{frag!r}"
        )