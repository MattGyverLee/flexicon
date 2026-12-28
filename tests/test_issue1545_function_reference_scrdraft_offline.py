#
#   test_issue1545_function_reference_scrdraft_offline.py
#
#   Pins ScrDraftOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1545).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### ScrDraftOperations"
_NEXT_SECTION = "### FLExProject (top-level)"

_REQUIRED_FRAGMENTS = (
    ("accessor", "`project.ScrDrafts`"),
    ("get all", "`project.ScrDrafts.GetAll()`"),
    ("create", "`project.ScrDrafts.Create(description, type=\"saved_version\")`"),
    ("delete", "`project.ScrDrafts.Delete(draft_or_hvo)`"),
    ("find", "`project.ScrDrafts.Find(description)`"),
    ("get description", "`project.ScrDrafts.GetDescription(draft_or_hvo)`"),
    ("set description", "`project.ScrDrafts.SetDescription(draft_or_hvo, text)`"),
    ("get books", "`project.ScrDrafts.GetBooks(draft_or_hvo)`"),
    ("archived drafts os", "`ArchivedDraftsOC`"),
    ("draft factory", "IScrDraftFactory.Create"),
    ("scr draft type", "`ScrDraftType`"),
    ("scalar description", "scalar `String`"),
    ("scr books pointer", "`project.ScrBooks`"),
)


def _scrdraft_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(f"\n\n---\n\n{_NEXT_SECTION}", start)
    return text[start:end]


def test_function_reference_scrdraft_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### ScrDraftOperations"
    )
    section = _scrdraft_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md ScrDraftOperations section is missing "
        f"required fragments: {missing}"
    )