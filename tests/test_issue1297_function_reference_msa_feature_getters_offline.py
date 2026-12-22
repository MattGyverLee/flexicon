#
#   test_issue1297_function_reference_msa_feature_getters_offline.py
#
#   Pins MSA feature-structure getters in docs/FUNCTION_REFERENCE.md (issue #1297).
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
    ("GetStemFeatures entry", "`project.MSA.GetStemFeatures(sense_or_msa)`"),
    ("MsFeaturesOA", "IMoStemMsa.MsFeaturesOA"),
    ("MakeFeatStruc pair", "project.InflectionFeatures.MakeFeatStruc"),
    ("issue #544 stem", "issue #544"),
    ("GetInflAffFeatures entry", "`project.MSA.GetInflAffFeatures(sense_or_msa)`"),
    ("InflFeatsOA", "IMoInflAffMsa.InflFeatsOA"),
    ("GetDerivFromFeatures entry", "`project.MSA.GetDerivFromFeatures(sense_or_msa)`"),
    ("GetDerivToFeatures entry", "`project.MSA.GetDerivToFeatures(sense_or_msa)`"),
    ("FromMsFeaturesOA", "IMoDerivAffMsa.FromMsFeaturesOA"),
    ("ToMsFeaturesOA", "ToMsFeaturesOA"),
    ("GetFeatures entry", "`project.MSA.GetFeatures(sense_or_msa, slot=None)`"),
    ("MoDerivAffMsa slot", "MoDerivAffMsa"),
    ("unclassified", "MoUnclassifiedAffixMsa"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_feature_getters_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"required #544 feature-getter fragments: {missing}"
    )