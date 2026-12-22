#
#   test_issue1301_function_reference_msa_sync_offline.py
#
#   Pins MSA sync helpers in docs/FUNCTION_REFERENCE.md (issue #1301).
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
    ("GetSyncable entry", "`project.MSA.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("ApplySyncable entry", "ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)"),
    ("issue #251", "issue #251"),
    ("stem feats", "MsFeaturesOA"),
    ("infl feats", "InflFeatsOA"),
    ("deriv from slot", "FromMsFeaturesOA"),
    ("unclassified empty", "MoUnclassifiedAffixMsa"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_sync_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"issue #1301 fragments: {missing}"
    )