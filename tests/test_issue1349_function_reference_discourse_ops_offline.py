#
#   test_issue1349_function_reference_discourse_ops_offline.py
#
#   Offline ratchet for #1349: FUNCTION_REFERENCE documents DiscourseOperations.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### DiscourseOperations"
_SECTION_END = "## Phase 10:"

_BANNED_FRAGMENTS = (
    "project.Discourse.GetAllCharts()",
    "project.Discourse.CreateChart(name, text)",
    "IDsConstChartRepository.AllInstances()",
)

_REQUIRED_FRAGMENTS = (
    "DiscourseDataOA.ChartsOC",
    "BasedOnRA",
    "project.Discourse.GetAllCharts(text_or_hvo)",
    "project.Discourse.CreateChart(text_or_hvo, name, chart_type=\"constituent\")",
    "chart_type=\"constituent\"",
    "project.Discourse.GetChartName(chart_or_hvo, wsHandle=None)",
    "project.Discourse.DeleteRow(row_or_hvo)",
    "project.Discourse.GetCells(row_or_hvo)",
    "project.Discourse.GetOwningText(chart_or_hvo)",
    "project.Discourse.Duplicate(item_or_hvo, insert_after=False, deep=True)",
    "project.Discourse.GetSyncableProperties(item, include_stored_inactive=False)",
    "does not implement `ApplySyncableProperties`",
    "project.Discourse.CompareTo(item1, item2, ops1=None, ops2=None)",
    "issue **#251**",
)


def _discourse_operations_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_discourse_operations_1349_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _discourse_operations_section(text)
    banned = [frag for frag in _BANNED_FRAGMENTS if frag in section]
    assert not banned, (
        "FUNCTION_REFERENCE DiscourseOperations section still has pre-#1349 "
        f"fragments: {banned}"
    )
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE DiscourseOperations section missing "
        f"#1349 fragments: {missing}"
    )