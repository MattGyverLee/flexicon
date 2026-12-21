#
#   test_issue1234_changelog_831_832_offline.py
#
#   Offline ratchet for #1234: CHANGELOG must not promise #831/#832 4.14.0 helpers.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_CHANGELOG = _REPO_ROOT / "CHANGELOG.md"

_FORBIDDEN = (
    "purpose-built methods are planned for 4.14.0",
    "planned for 4.14.0.",
)

_REQUIRED = (
    "no dedicated example-audio Operations API in 4.14.0",
    "No Operations helper sets those row fields",
)


def test_changelog_831_832_no_false_4140_helper_promises():
    text = _CHANGELOG.read_text(encoding="utf-8")
    for frag in _FORBIDDEN:
        assert frag not in text, (
            f"CHANGELOG.md must not contain stale 4.14.0 helper promise: {frag!r} (#1234)"
        )
    for frag in _REQUIRED:
        assert frag in text, (
            f"CHANGELOG.md is missing required #1234 contract fragment: {frag!r}"
        )