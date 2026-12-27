#
#   test_issue1327_function_reference_example_dup_sync_offline.py
#
#   Offline ratchet for #1327: FUNCTION_REFERENCE documents ExampleOperations
#   Duplicate, Reorder, and sync-engine trio.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 6: Example Sentences & Pictures"
_SECTION_END = "## Phase 7: Lexical Sense Operations"

_REQUIRED_FRAGMENTS = (
    "project.Examples.Duplicate(item_or_hvo, insert_after=True, deep=False)",
    "issue **#552**",
    "issue **#989**",
    "project.Examples.Reorder(sense_or_hvo, example_list)",
    "project.Examples.GetSyncableProperties(item, include_stored_inactive=False)",
    "project.Examples.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False, strict_translation_types=False)",
    "GetLastTranslationGuidReplacements",
    "issue **#1012**",
    "project.Examples.CompareTo(item1, item2, ops1=None, ops2=None)",
    "differences.guid_only_keys",
    "issue **#995**",
    "issue **#251**",
)


def _example_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    example_start = block.index("### ExampleOperations")
    picture_start = block.index("### PictureOperations", example_start)
    return block[example_start:picture_start]


def test_function_reference_example_dup_sync_1327_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _example_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE ExampleOperations section missing "
        f"#1327 fragments: {missing}"
    )