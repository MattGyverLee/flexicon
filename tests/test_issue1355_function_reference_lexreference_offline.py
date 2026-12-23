#
#   test_issue1355_function_reference_lexreference_offline.py
#
#   Pins LexReferenceOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1355).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### LexReferenceOperations"
_SECTION_END = "---"

_REQUIRED_FRAGMENTS = (
    ("project.LexReferences accessor", "`project.LexReferences.GetAllTypes()`"),
    ("sync owner_guid", "`owner_guid`"),
    ("sync targets_rs", "`targets_rs`"),
    ("no ReferenceTypeRA", "ReferenceTypeRA` is not on"),
    ("sync trio export", "`project.LexReferences.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("sync trio apply", "`project.LexReferences.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`"),
    ("sync trio compare", "`project.LexReferences.CompareTo(item1, item2, ops1=None, ops2=None)`"),
    ("complex forms", "`project.LexReferences.GetComplexFormEntries(entry)`"),
    ("create ref", "`project.LexReferences.Create(ref_type_or_name, targets)`"),
)

_BANNED_IN_DOC = (
    "### LexReferenceOperations\n\n*(Methods",
)


def _lexreference_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index("\n\n---\n\n## Phase 3", start)
    return text[start:end]


def test_function_reference_lexreference_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### LexReferenceOperations"
    )
    for banned in _BANNED_IN_DOC:
        assert banned not in text
    section = _lexreference_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md LexReferenceOperations section is missing "
        f"required fragments: {missing}"
    )