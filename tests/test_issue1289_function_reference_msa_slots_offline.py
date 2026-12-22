#
#   test_issue1289_function_reference_msa_slots_offline.py
#
#   Pins infl-affix slot and deriv-POS MSA helpers in
#   docs/FUNCTION_REFERENCE.md (issue #1289).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### MSAOperations (`project.MSA`)"
_SECTION_END = "### PhonologicalRuleOperations (`project.PhonRules`)"

_REQUIRED_FRAGMENTS = (
    ("SetDerivAffMsaPos entry", "`project.MSA.SetDerivAffMsaPos(sense, from_pos=None, to_pos=None)`"),
    ("SetDerivAffMsaPos LCM", "IMoDerivAffMsa.FromPartOfSpeechRA"),
    ("SetInflAffMsaSlots entry", "`project.MSA.SetInflAffMsaSlots(sense, slots, replace=True)`"),
    ("SetInflAffMsaSlots LCM", "IMoInflAffMsa.SlotsRC.Clear()"),
    ("GetInflAffMsaSlots entry", "`project.MSA.GetInflAffMsaSlots(sense_or_msa)`"),
    ("GetInflAffMsaSlots LCM", "MorphoSyntaxAnalysisRA"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_slots_and_deriv_pos_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"required #542 slot/deriv-POS fragments: {missing}"
    )