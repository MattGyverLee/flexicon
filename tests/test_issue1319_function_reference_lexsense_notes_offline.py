#
#   test_issue1319_function_reference_lexsense_notes_offline.py
#
#   Offline ratchet for #1319: FUNCTION_REFERENCE documents LexSenseOperations
#   multilingual notes, ITsString metadata, and recursive traversal helpers.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 7: Lexical Sense Operations"
_SECTION_END = "## Phase 8: Pronunciations, Variants & Allomorphs"

_REQUIRED_FRAGMENTS = (
    "project.Senses.GetAll(entry_or_hvo=None, recursive=True)",
    "recursive=False",
    "project.Senses.GetSubsenses(sense_or_hvo, recursive=True)",
    "project.Senses.GetDefinitionOrGloss(sense_or_hvo, wsHandle=None)",
    "project.Senses.GetBibliography(sense_or_hvo, wsHandle=None)",
    "project.Senses.SetGeneralNote(sense_or_hvo, text, wsHandle=None)",
    "project.Senses.GetRestrictions(sense_or_hvo, wsHandle=None)",
    "project.Senses.GetSource(sense_or_hvo, wsHandle=None)",
    "issue **#43**",
    "project.Senses.SetScientificName(sense_or_hvo, text, wsHandle=None)",
    "issue **#41**",
    "project.Senses.SetImportResidue(sense_or_hvo, text, wsHandle=None)",
)


def _lexsense_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    sense_start = block.index("### LexSenseOperations")
    return block[sense_start:]


def test_function_reference_lexsense_notes_1319_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _lexsense_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE LexSenseOperations section missing "
        f"#1319 fragments: {missing}"
    )