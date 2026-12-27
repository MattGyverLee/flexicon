#
#   test_issue1351_function_reference_phase8_allomorph_pointer_offline.py
#
#   Offline ratchet for #1351: Phase 8 AllomorphOperations points to Phase 11.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_PHASE8_START = "## Phase 8: Pronunciations, Variants & Allomorphs"
_PHASE9_START = "## Phase 9: WfiAnalysis, Filters & Discourse"

_REQUIRED_POINTER = (
    "See **Phase 11: Allomorphs, Media, Persons & Agents** for the "
    "`project.Allomorphs` catalog."
)

_BANNED_STUB = "file not fully read"


def _phase8_allomorph_subsection(text: str) -> str:
    phase8_start = text.index(_PHASE8_START)
    phase9_start = text.index(_PHASE9_START, phase8_start)
    phase8 = text[phase8_start:phase9_start]
    marker = "### AllomorphOperations"
    start = phase8.index(marker)
    return phase8[start:]


def test_function_reference_phase8_allomorph_points_to_phase11():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _phase8_allomorph_subsection(text)
    assert _REQUIRED_POINTER in section, (
        "docs/FUNCTION_REFERENCE.md Phase 8 AllomorphOperations must point to "
        "Phase 11 project.Allomorphs catalog"
    )
    assert _BANNED_STUB not in section, (
        "docs/FUNCTION_REFERENCE.md Phase 8 AllomorphOperations still has the "
        "obsolete stub placeholder"
    )