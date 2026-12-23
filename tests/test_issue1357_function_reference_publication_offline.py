#
#   test_issue1357_function_reference_publication_offline.py
#
#   Pins PublicationOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1357).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### PublicationOperations"
_SECTION_END = "### TranslationTypeOperations"

_REQUIRED_FRAGMENTS = (
    ("project.Publications accessor", "`project.Publications.GetAll(recursive=True)`"),
    ("PublicationTypesOA", "`ILexDb.PublicationTypesOA`"),
    ("page layout Abbreviation", "layout description stored in Abbreviation"),
    ("default list order", "first item in ``PublicationTypesOA.PossibilitiesOS``"),
    ("page dimensions SortKey", "`ICmPossibility.SortKey`` encoded as inches"),
    ("header footer Comment", "`ICmPossibility.Comment.get_String()``"),
    ("sync export", "`project.Publications.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)`"),
    ("compare", "`CompareTo(item1_or_hvo, item2_or_hvo)`"),
)

_BANNED_IN_DOC = (
    "### PublicationOperations\n\n*(Methods",
)


def _publication_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_publication_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### PublicationOperations"
    )
    for banned in _BANNED_IN_DOC:
        assert banned not in text
    section = _publication_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md PublicationOperations section is missing "
        f"required fragments: {missing}"
    )