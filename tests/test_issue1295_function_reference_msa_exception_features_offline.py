#
#   test_issue1295_function_reference_msa_exception_features_offline.py
#
#   Pins MSA exception-feature helpers in docs/FUNCTION_REFERENCE.md (issue #1295).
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
    ("GetExceptionFeatures entry", "`project.MSA.GetExceptionFeatures(msa_or_hvo, side=\"from\")`"),
    ("ProdRestrictRC stem", "IMoStemMsa.ProdRestrictRC"),
    ("FromProdRestrictRC", "FromProdRestrictRC"),
    ("ToProdRestrictRC", "ToProdRestrictRC"),
    ("ProdRestrictOA", "MorphologicalDataOA.ProdRestrictOA"),
    ("issue #574", "issue #574"),
    ("AddExceptionFeature entry", "`project.MSA.AddExceptionFeature(msa_or_hvo, feature_or_hvo, side=\"from\")`"),
    ("RemoveExceptionFeature entry", "`project.MSA.RemoveExceptionFeature(msa_or_hvo, feature_or_hvo, side=\"from\")`"),
    ("Restrictions distinction", "Restrictions multistring"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_exception_features_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"issue #1295 fragments: {missing}"
    )