#
#   test_issue1309_function_reference_allomorph_sync_offline.py
#
#   Pins Allomorph sync helpers in docs/FUNCTION_REFERENCE.md (issue #1309).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### AllomorphOperations"
_SECTION_END = "### MediaOperations"

_REQUIRED_FRAGMENTS = (
    ("GetSyncable entry", "`project.Allomorphs.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("ApplySyncable entry", "ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)"),
    ("CompareTo entry", "`CompareTo(item1, item2, ops1=None, ops2=None)`"),
    ("issue #251", "issue #251"),
    ("affix MsEnvFeatures", "MsEnvFeatures"),
    ("affix-only note", "MoAffixAllomorph"),
    ("stem omits key-pair", "MoStemAllomorph"),
    ("MorphTypeRA export", "MorphTypeRA"),
)


def _allomorph_section(text: str) -> str:
    start = text.rindex(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_allomorph_operations_sync_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _allomorph_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md Phase 11 AllomorphOperations section is missing "
        f"issue #1309 fragments: {missing}"
    )