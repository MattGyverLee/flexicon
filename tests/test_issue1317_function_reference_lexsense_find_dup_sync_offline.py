#
#   test_issue1317_function_reference_lexsense_find_dup_sync_offline.py
#
#   Offline ratchet for #1317: FUNCTION_REFERENCE documents
#   LexSenseOperations Find, Duplicate, and sync-engine trio.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 7: Lexical Sense Operations"
_SECTION_END = "## Phase 8: Pronunciations, Variants & Allomorphs"

_REQUIRED_FRAGMENTS = (
    "project.Senses.Find(gloss, wsHandle=None)",
    "normalize_match_key",
    "project.Senses.Duplicate(item_or_hvo, insert_after=True, deep=True)",
    "#646",
    "project.Senses.GetSyncableProperties(item, include_stored_inactive=False)",
    "#251",
    "DoNotPublishInRC",
    "fill_gaps=True",
    "project.Senses.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)",
    "project.Senses.CompareTo(item1, item2, ops1=None, ops2=None)",
    "differences_dict",
)


def _lexsense_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    sense_start = block.index("### LexSenseOperations")
    return block[sense_start:]


def test_function_reference_lexsense_find_dup_sync_1317_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _lexsense_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE LexSenseOperations section missing "
        f"#1317 fragments: {missing}"
    )