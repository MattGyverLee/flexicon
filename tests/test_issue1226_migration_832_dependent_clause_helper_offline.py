#
#   test_issue1226_migration_832_dependent_clause_helper_offline.py
#
#   Offline ratchet for #1226: #832 dependent-clause row fields (no 4.14.0 helper).
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("no helper shipped", "no Operations helper in 4.14.0"),
    ("warn on Normal", "[WARN]"),
    ("row field names", "StartDependentClauseGroup"),
    ("raw LCM", "raw LCM"),
)


def test_migration_guide_832_no_false_helper_promise():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    assert "4.14.0 helper arrives" not in text, (
        "docs/MIGRATION_GUIDE.md must not promise a forthcoming 4.14.0 "
        "dependent-clause helper (#1226)"
    )
    section_start = text.find("## Breaking Change: Dependent clauses take chart rows")
    assert section_start != -1, "missing #832 migration section"
    section = text[section_start : section_start + 2500]
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md #832 section is missing required #1226 fragments: "
        f"{missing}"
    )