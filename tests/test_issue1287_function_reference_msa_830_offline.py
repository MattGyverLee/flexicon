#
#   test_issue1287_function_reference_msa_830_offline.py
#
#   Pins stem MSA inflection-class accessors in docs/FUNCTION_REFERENCE.md
#   (issue #1287).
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
    ("GetInflectionClass entry", "`project.MSA.GetInflectionClass(msa_or_hvo)`"),
    ("GetInflectionClass LCM", "IMoStemMsa.InflectionClassRA"),
    ("SetInflectionClass entry", "`project.MSA.SetInflectionClass(msa_or_hvo, infl_class_or_hvo_or_None)`"),
    ("SetInflectionClass validation", "FP_ParameterError"),
    ("830 affix pointer", "project.Allomorphs.AddInflectionClass"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_inflection_class_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"required #573/#830 fragments: {missing}"
    )