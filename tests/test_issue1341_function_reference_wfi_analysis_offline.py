#
#   test_issue1341_function_reference_wfi_analysis_offline.py
#
#   Offline ratchet for #1341: FUNCTION_REFERENCE documents WfiAnalysisOperations
#   with correct FLExProject accessor and Duplicate / sync pair.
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

_BANNED = "project.WfiAnalysis."

_REQUIRED_FRAGMENTS = (
    "project.WfiAnalyses.ApproveAnalysis(analysis_or_hvo)",
    "project.WfiAnalyses.Duplicate(item_or_hvo, insert_after=False, deep=False)",
    "AnalysesOC` is not positionally ordered",
    "project.WfiAnalyses.GetSyncableProperties(item, include_stored_inactive=False)",
    "does not implement `ApplySyncableProperties`",
    "project.WfiAnalyses.CompareTo(item1, item2, ops1=None, ops2=None)",
    "issue **#251**",
)


def _wfi_analysis_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    wf_start = block.index("### WfiAnalysisOperations")
    return block[wf_start:]


def test_function_reference_wfi_analysis_1341_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _wfi_analysis_section(text)
    assert _BANNED not in section, (
        "FUNCTION_REFERENCE WfiAnalysisOperations still uses banned "
        f"{_BANNED!r} accessor (use project.WfiAnalyses)"
    )
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE WfiAnalysisOperations section missing "
        f"#1341 fragments: {missing}"
    )