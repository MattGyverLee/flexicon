#
#   test_issue1333_function_reference_reversal_offline.py
#
#   Offline ratchet for #1333: FUNCTION_REFERENCE documents ReversalIndexes
#   and ReversalEntries (Phase 3 catalog).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 3: Reversal Index Operations"
_SECTION_END = "## Phase 4: Writing System Operations"

_REQUIRED_FRAGMENTS = (
    "### ReversalIndexOperations",
    "project.ReversalIndexes.GetAll()",
    "project.ReversalIndexes.Create(name, writing_system, guid=None)",
    "issue **#605**",
    "issue **#619**",
    "project.ReversalIndexes.ExportToLIFT(index_or_hvo, path)",
    "### ReversalIndexEntryOperations",
    "project.ReversalEntries.Create(index_or_hvo, form, sense=None, wsHandle=None, guid=None)",
    "project.ReversalEntries.FindByHvo(hvo)",
    "issue **#716**",
    "project.ReversalEntries.GetSubentries(entry_or_hvo)",
)

_BANNED_IN_SECTION = (
    "Use the modular APIs instead",
)


def _phase3_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_reversal_1333_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _phase3_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE Phase 3 reversal catalog missing fragments: "
        + ", ".join(missing)
    )
    for banned in _BANNED_IN_SECTION:
        assert banned not in section, (
            f"FUNCTION_REFERENCE Phase 3 still contains removal-only stub: {banned!r}"
        )