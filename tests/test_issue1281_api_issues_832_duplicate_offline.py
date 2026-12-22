#
#   test_issue1281_api_issues_832_duplicate_offline.py
#
#   Offline ratchet for #1281: Category 8 must have exactly one #832
#   DependentClausesRS row (merged #1239 + MIGRATION_GUIDE contract).
#
#   Platform: Python 3
#
#   Copyright 2026
#

import re
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_API_ISSUES = _REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_TRAP = "`DependentClausesRS` holds markers (#832)"
_REQUIRED = (
    "no Operations helper sets those row fields in 4.14.0",
    "MIGRATION_GUIDE.md` #832",
    "warn-only on `Normal`",
)


def test_api_issues_category8_single_832_dependent_clause_row():
    text = _API_ISSUES.read_text(encoding="utf-8")
    start = text.find("### Wrong element type / missing backreference")
    assert start != -1
    end = text.find("### CORRECTED", start)
    assert end != -1
    subsection = text[start:end]

    rows = [
        line
        for line in subsection.splitlines()
        if line.startswith("|") and _TRAP in line
    ]
    assert len(rows) == 1, (
        f"expected exactly one Category 8 #832 row, found {len(rows)}"
    )

    for frag in _REQUIRED:
        assert frag in rows[0], f"merged #832 row missing contract fragment: {frag!r}"

    assert not re.search(r"until the 4\.14\.0 helper", subsection), (
        "#1239 stale 4.14.0 helper promise must not return"
    )