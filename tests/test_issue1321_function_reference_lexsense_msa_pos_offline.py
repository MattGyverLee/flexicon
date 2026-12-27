#
#   test_issue1321_function_reference_lexsense_msa_pos_offline.py
#
#   Pins LexSenseOperations MSA/POS helper rows in docs/FUNCTION_REFERENCE.md
#   (issue #1321).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### LexSenseOperations"
_SECTION_END = "## Phase 8:"

_REQUIRED_FRAGMENTS = (
    ("GetMSA row", "#### `project.Senses.GetMSA(sense_or_hvo)`"),
    ("GetMSA return", "issue **#343**"),
    ("GetGrammaticalInfoText row", "#### `project.Senses.GetGrammaticalInfoText(sense_or_hvo)`"),
    ("GetGrammaticalInfoText #575", "issue **#575**"),
    ("GetPartOfSpeechObject row", "#### `project.Senses.GetPartOfSpeechObject(sense_or_hvo)`"),
    ("GetPartOfSpeechObject #232", "issue **#232**"),
    ("SetPartOfSpeech msa_kind", "msa_kind='auto'"),
    ("SetPartOfSpeech deriv to_pos", "issue **#91**"),
    ("MSA.GetLongName pointer", "project.MSA.GetLongName"),
)


def _lexsense_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_lexsense_msa_pos_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _lexsense_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md LexSenseOperations section is missing "
        f"required #1321 MSA/POS fragments: {missing}"
    )