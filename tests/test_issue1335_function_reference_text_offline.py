#
#   test_issue1335_function_reference_text_offline.py
#
#   Pins TextOperations catalog entries in docs/FUNCTION_REFERENCE.md (issue #1335).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### TextOperations"
_SECTION_END = "### WordformOperations"

_REQUIRED_FRAGMENTS = (
    ("Create guid hooks", "contents_guid=None)"),
    ("Find", "project.Texts.Find(title"),
    ("GetTitle", "project.Texts.GetTitle("),
    ("GetSource #826", "issue **#826**"),
    ("GetGenres", "project.Texts.GetGenres("),
    ("Duplicate", "project.Texts.Duplicate("),
    ("sync trio GetSyncable", "project.Texts.GetSyncableProperties("),
    ("sync trio ApplySyncable", "project.Texts.ApplySyncableProperties("),
    ("sync trio CompareTo", "project.Texts.CompareTo("),
    ("media_uris", "media_uris"),
    ("IsTranslated", "project.Texts.GetIsTranslated("),
)


def _text_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_text_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _text_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md TextOperations section is missing "
        f"required #1335 fragments: {missing}"
    )