#
#   test_issue1303_function_reference_msa_setstempos_offline.py
#
#   Pins SetStemMsaPos keep_inflection_class contract in
#   docs/FUNCTION_REFERENCE.md (issue #1303).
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
    ("signature", "`project.MSA.SetStemMsaPos(sense, pos, keep_inflection_class=True)`"),
    ("parameter name", "keep_inflection_class"),
    ("inflection class LCM", "InflectionClassRA"),
    ("issue reference", "#573"),
    ("opt out", "Pass `False`"),
)

_STALE_SIGNATURE = "`project.MSA.SetStemMsaPos(sense, pos)`"


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_setstempos_keep_infl_class_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    assert _STALE_SIGNATURE not in section, (
        "docs/FUNCTION_REFERENCE.md MSAOperations still shows the pre-#573 "
        "two-argument SetStemMsaPos signature"
    )
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"issue #1303 SetStemMsaPos fragments: {missing}"
    )