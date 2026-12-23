#
#   test_issue1347_function_reference_filter_ops_offline.py
#
#   Offline ratchet for #1347: FUNCTION_REFERENCE documents FilterOperations.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### FilterOperations"
_SECTION_END = "### DiscourseOperations"

_BANNED_FRAGMENTS = (
    "project.Filters.Create(name, app_type)",
    "ICmFilterRepository",
    "project.Filters.GetName(filter_or_hvo, wsHandle=None)",
)

_REQUIRED_FRAGMENTS = (
    "saved JSON filters",
    "FilterTypes",
    "project.Filters.Create(name, filter_type, criteria)",
    "project.Filters.Find(name)",
    "project.Filters.ApplyFilter(filter_obj, object_collection)",
    "project.Filters.ExportFilter(filter_obj, file_path)",
    "project.Filters.ImportFilter(file_path, rename_if_exists=False)",
    "project.Filters.Duplicate(item_or_hvo, insert_after=True, deep=False)",
    "project.Filters.GetSyncableProperties(item, include_stored_inactive=False)",
    "does not implement `ApplySyncableProperties`",
    "project.Filters.CompareTo(item1, item2, ops1=None, ops2=None)",
    "issue **#251**",
)


def _filter_operations_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_filter_operations_1347_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _filter_operations_section(text)
    banned = [frag for frag in _BANNED_FRAGMENTS if frag in section]
    assert not banned, (
        "FUNCTION_REFERENCE FilterOperations section still has pre-#1347 "
        f"fragments: {banned}"
    )
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE FilterOperations section missing "
        f"#1347 fragments: {missing}"
    )