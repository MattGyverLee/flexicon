#
#   test_issue1311_function_reference_allomorph_dup_orphan_offline.py
#
#   Pins Allomorph Duplicate / RemoveOrphaned in docs/FUNCTION_REFERENCE.md (issue #1311).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### AllomorphOperations"
_SECTION_END = "### MediaOperations"

_REQUIRED_FRAGMENTS = (
    ("Duplicate entry", "`project.Allomorphs.Duplicate(item_or_hvo, insert_after=True, deep=False)`"),
    ("issue #646", "issue **#646**"),
    ("deep ignored", "no effect"),
    ("RemoveOrphaned entry", "`project.Allomorphs.RemoveOrphaned(entry=None, progress=None)`"),
    ("issue #231", "issue **#231**"),
    ("lexeme duplicate", "LexemeFormOA"),
    ("invalid stale", "IsValidObject"),
    ("result type", "RemoveOrphanedAlternatesResult"),
    ("unused alternates kept", "not referenced"),
)


def _allomorph_section(text: str) -> str:
    start = text.rindex(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_allomorph_operations_duplicate_and_remove_orphaned():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _allomorph_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md Phase 11 AllomorphOperations section is missing "
        f"issue #1311 fragments: {missing}"
    )