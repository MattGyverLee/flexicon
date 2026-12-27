#
#   test_issue1325_function_reference_lexentry_multistring_offline.py
#
#   Pins LexEntryOperations analysis MultiString rows in
#   docs/FUNCTION_REFERENCE.md (issue #1325).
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
    ("GetBibliography row", "#### `project.LexEntry.GetBibliography(entry_or_hvo, wsHandle=None)`"),
    ("SetBibliography row", "#### `project.LexEntry.SetBibliography(entry_or_hvo, text, wsHandle=None)`"),
    ("GetComment row", "#### `project.LexEntry.GetComment(entry_or_hvo, wsHandle=None)`"),
    ("SetComment row", "#### `project.LexEntry.SetComment(entry_or_hvo, text, wsHandle=None)`"),
    ("GetLiteralMeaning row", "#### `project.LexEntry.GetLiteralMeaning(entry_or_hvo, wsHandle=None)`"),
    ("LiteralMeaning #1031", "variant **#1031**"),
    ("SetLiteralMeaning row", "#### `project.LexEntry.SetLiteralMeaning(entry_or_hvo, text, wsHandle=None)`"),
    ("GetRestrictions row", "#### `project.LexEntry.GetRestrictions(entry_or_hvo, wsHandle=None)`"),
    ("Restrictions #1035", "variant **#1035**"),
    ("SetRestrictions row", "#### `project.LexEntry.SetRestrictions(entry_or_hvo, text, wsHandle=None)`"),
    ("GetSummaryDefinition row", "#### `project.LexEntry.GetSummaryDefinition(entry_or_hvo, wsHandle=None)`"),
    ("SummaryDefinition #1033", "variant **#1033**"),
    ("SetSummaryDefinition row", "#### `project.LexEntry.SetSummaryDefinition(entry_or_hvo, text, wsHandle=None)`"),
    ("sync #251", "sync **#251**"),
    ("analysis WS default", "analysis WS default"),
)


def _lexentry_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_lexentry_multistring_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _lexentry_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md LexEntryOperations section is missing "
        f"required #1325 fragments: {missing}"
    )