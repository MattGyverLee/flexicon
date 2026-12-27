#
#   test_issue1345_function_reference_wfi_morph_bundle_offline.py
#
#   Offline ratchet for #1345: FUNCTION_REFERENCE documents WfiMorphBundleOperations.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 9: WfiAnalysis, Filters & Discourse"
_SECTION_END = "### FilterOperations"

_REQUIRED_FRAGMENTS = (
    "### WfiMorphBundleOperations",
    "project.WfiMorphBundles.GetAll(analysis_or_hvo)",
    "project.WfiMorphBundles.Create(analysis_or_hvo, guid=None)",
    "project.WfiMorphBundles.Duplicate(item_or_hvo, insert_after=True, deep=False)",
    "project.WfiMorphBundles.Reorder(analysis_or_hvo, bundle_list)",
    "project.WfiMorphBundles.GetSyncableProperties(item, include_stored_inactive=False)",
    "does not implement `ApplySyncableProperties`",
    "project.WfiMorphBundles.CompareTo(item1, item2, ops1=None, ops2=None)",
    "effective `InflClassRA` (via linked MSA)",
    "issue **#251**",
)


def _wfi_morph_bundle_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    morph_start = block.index("### WfiMorphBundleOperations")
    return block[morph_start:]


def test_function_reference_wfi_morph_bundle_1345_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _wfi_morph_bundle_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE WfiMorphBundleOperations section missing "
        f"#1345 fragments: {missing}"
    )