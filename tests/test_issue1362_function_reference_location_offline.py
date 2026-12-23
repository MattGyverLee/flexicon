#
#   test_issue1362_function_reference_location_offline.py
#
#   Pins LocationOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1362).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### LocationOperations"
_PHASE_12 = "## Phase 12: Translation Types, Semantic Domains & Possibility Lists"

_REQUIRED_FRAGMENTS = (
    ("accessor singular", "`project.Location` (singular)"),
    ("GetAll", "`project.Location.GetAll(recursive=True)`"),
    ("Create parent kw", "`project.Location.Create(name, wsHandle=None, alias=None, parent=None)`"),
    ("geo trap", "issue **#453**"),
    ("Duplicate", "`project.Location.Duplicate(location_or_hvo, insert_after=True, deep=True)`"),
    ("sync export", "`project.Location.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("sync compare", "`CompareTo(item1, item2, ops1=None, ops2=None)`"),
    ("LocationsOA", "`ILangProject.LocationsOA`"),
)


def _location_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(f"\n\n---\n\n{_PHASE_12}", start)
    return text[start:end]


def test_function_reference_location_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### LocationOperations"
    )
    section = _location_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md LocationOperations section is missing "
        f"required fragments: {missing}"
    )