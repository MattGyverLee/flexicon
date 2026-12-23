#
#   test_issue1353_function_reference_etymology_offline.py
#
#   Pins EtymologyOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1353).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### EtymologyOperations"
_SECTION_END = "---"

_REQUIRED_FRAGMENTS = (
    ("project.Etymology accessor", "`project.Etymology.GetAll(entry_or_hvo=None)`"),
    ("Source LanguageNotes note", "no `Source` field (issue **#325**"),
    ("sync trio export", "`project.Etymology.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("sync trio apply", "`project.Etymology.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)`"),
    ("sync trio compare", "`project.Etymology.CompareTo(item1, item2, ops1=None, ops2=None)`"),
    ("duplicate placement", "issue **#597** placement"),
    ("language_rs", "`language_rs` GUID list"),
)

_BANNED_IN_DOC = (
    "### EtymologyOperations\n\n*(Methods",
)


def _etymology_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index("\n\n---\n\n## Phase 3", start)
    return text[start:end]


def test_function_reference_etymology_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### EtymologyOperations"
    )
    for banned in _BANNED_IN_DOC:
        assert banned not in text
    section = _etymology_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md EtymologyOperations section is missing "
        f"required fragments: {missing}"
    )