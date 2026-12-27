#
#   test_issue1343_function_reference_wfi_gloss_offline.py
#
#   Offline ratchet for #1343: FUNCTION_REFERENCE documents WfiGlossOperations.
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
    "### WfiGlossOperations",
    "project.WfiGlosses.GetAll(analysis_or_hvo)",
    "project.WfiGlosses.Create(analysis_or_hvo, form, wsHandle=None, guid=None)",
    "project.WfiGlosses.Duplicate(item_or_hvo, insert_after=False, deep=False)",
    "`MeaningsOC` is not positionally ordered",
    "project.WfiGlosses.GetSyncableProperties(item, include_stored_inactive=False)",
    "does not implement `ApplySyncableProperties`",
    "project.WfiGlosses.CompareTo(item1, item2, ops1=None, ops2=None)",
    "project.WfiGlosses.CopyGloss(gloss_or_hvo, target_analysis_or_hvo)",
    "issue **#251**",
)


def _wfi_gloss_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    gloss_start = block.index("### WfiGlossOperations")
    return block[gloss_start:]


def test_function_reference_wfi_gloss_1343_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _wfi_gloss_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE WfiGlossOperations section missing "
        f"#1343 fragments: {missing}"
    )