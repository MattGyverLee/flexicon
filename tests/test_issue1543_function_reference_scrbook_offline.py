#
#   test_issue1543_function_reference_scrbook_offline.py
#
#   Pins ScrBookOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1543).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### ScrBookOperations"
_NEXT_SECTION = "### FLExProject (top-level)"

_REQUIRED_FRAGMENTS = (
    ("accessor", "`project.ScrBooks`"),
    ("get all", "`project.ScrBooks.GetAll()`"),
    ("create", "`project.ScrBooks.Create(canonical_num, title=None)`"),
    ("delete", "`project.ScrBooks.Delete(book_or_hvo)`"),
    ("find canonical", "`project.ScrBooks.Find(canonical_num)`"),
    ("find name", "`project.ScrBooks.FindByName(name)`"),
    ("canonical num", "`project.ScrBooks.GetCanonicalNum(book_or_hvo)`"),
    ("title getters", "`project.ScrBooks.GetTitle(book_or_hvo, wsHandle=None)`"),
    ("title setters", "`project.ScrBooks.SetTitle(book_or_hvo, title, wsHandle=None)`"),
    ("sections", "`project.ScrBooks.GetSections(book_or_hvo)`"),
    ("Name not Title", "`IScrBook.Name`"),
    ("scripture books os", "`ScriptureBooksOS`"),
    ("scr sections pointer", "`project.ScrSections`"),
)


def _scrbook_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(f"\n\n---\n\n{_NEXT_SECTION}", start)
    return text[start:end]


def test_function_reference_scrbook_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### ScrBookOperations"
    )
    section = _scrbook_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md ScrBookOperations section is missing "
        f"required fragments: {missing}"
    )