#
#   test_issue1323_function_reference_lexentry_dup_sync_offline.py
#
#   Pins LexEntryOperations Create opts, Duplicate, and sync rows in
#   docs/FUNCTION_REFERENCE.md (issue #1323).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### LexEntryOperations"
_SECTION_END = "## Phase 3:"

_REQUIRED_FRAGMENTS = (
    ("Create create_blank_sense", "create_blank_sense=True"),
    ("Create guid", "issue **#973**"),
    ("Duplicate row", "#### `project.LexEntry.Duplicate(item_or_hvo, deep=True, *, insert_after=True)`"),
    ("Duplicate #646", "issue **#646**"),
    ("GetSyncableProperties row", "#### `project.LexEntry.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("GetSyncableProperties #251", "issue **#251**"),
    ("GetSyncableProperties #957", "issue **#957**"),
    ("ApplySyncableProperties row", "#### `project.LexEntry.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`"),
    ("ApplySyncableProperties #956", "issue **#956**"),
    ("CompareTo row", "#### `project.LexEntry.CompareTo(item1, item2, ops1=None, ops2=None)`"),
    ("CompareTo returns", "differences_dict"),
)


def _lexentry_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_lexentry_dup_sync_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _lexentry_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md LexEntryOperations section is missing "
        f"required #1323 fragments: {missing}"
    )