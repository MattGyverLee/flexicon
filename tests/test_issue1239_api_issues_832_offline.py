#
#   test_issue1239_api_issues_832_offline.py
#
#   Offline ratchet for #1239: API_ISSUES must not promise a #832 4.14.0 helper.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_API_ISSUES = _REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_FORBIDDEN = (
    "until the 4.14.0 helper",
)

_REQUIRED = "no Operations helper sets those row fields in 4.14.0"


def test_api_issues_832_no_false_4140_helper_promise():
    text = _API_ISSUES.read_text(encoding="utf-8")
    for frag in _FORBIDDEN:
        assert frag not in text, (
            "docs/API_ISSUES_CATEGORIZED.md must not contain stale 4.14.0 helper "
            f"promise: {frag!r} (#1239)"
        )
    assert _REQUIRED in text, (
        "docs/API_ISSUES_CATEGORIZED.md is missing required #1239 contract "
        f"fragment: {_REQUIRED!r}"
    )