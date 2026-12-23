#
#   test_issue1339_function_reference_wordform_dup_sync_offline.py
#
#   Offline ratchet for #1339: FUNCTION_REFERENCE documents WordformOperations
#   Duplicate and sync-engine trio.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 1: Core Text & Lexicon Objects"
_SECTION_END = "## Phase 2: Lexical Entry Operations"

_REQUIRED_FRAGMENTS = (
    "project.Wordforms.Duplicate(item_or_hvo, deep=False, *, insert_after=True)",
    "insert_after` is accepted for API uniformity",
    "project.Wordforms.GetSyncableProperties(item, include_stored_inactive=False)",
    "project.Wordforms.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)",
    "project.Wordforms.CompareTo(item1, item2, ops1=None, ops2=None)",
    "issue **#251**",
)


def _wordform_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    wf_start = block.index("### WordformOperations")
    return block[wf_start:]


def test_function_reference_wordform_dup_sync_1339_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _wordform_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE WordformOperations section missing "
        f"#1339 fragments: {missing}"
    )