#
#   test_issue1291_function_reference_msa_longname_type_offline.py
#
#   Pins MSA display/type helpers in docs/FUNCTION_REFERENCE.md (issue #1291).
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
    ("GetLongName entry", "`project.MSA.GetLongName(msa_or_hvo)`"),
    ("GetLongName LCM", "IMoMorphSynAnalysis.LongName"),
    ("GetMSAType entry", "`project.MSA.GetMSAType(msa_or_hvo)`"),
    ("GetMSAType LCM", "IMoMorphSynAnalysis.ClassName"),
    ("GetMSAType mapping", '"derivational"'),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_longname_and_type_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"issue #1291 fragments: {missing}"
    )