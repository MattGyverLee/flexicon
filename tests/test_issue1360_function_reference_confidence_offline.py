#
#   test_issue1360_function_reference_confidence_offline.py
#
#   Pins ConfidenceOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1360).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### ConfidenceOperations"
_PHASE_12 = "## Phase 12: Translation Types, Semantic Domains & Possibility Lists"

_REQUIRED_FRAGMENTS = (
    ("accessor GetAll", "`project.Confidence.GetAll()`"),
    ("notebook usage query", "`project.Confidence.GetAnalysesWithConfidence(level_or_hvo)`"),
    ("gloss rejection", "`project.Confidence.GetGlossesWithConfidence(level_or_hvo)`"),
    ("IWfiGloss trap", "`IWfiGloss` has no"),
    ("default level", "`project.Confidence.GetDefault()`"),
    ("sync export", "`project.Confidence.GetSyncableProperties(item_or_hvo, include_stored_inactive=False)`"),
    ("DataNotebook cross-link", "`DataNotebook.GetConfidence`"),
)


def _confidence_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(f"\n\n---\n\n{_PHASE_12}", start)
    return text[start:end]


def test_function_reference_confidence_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### ConfidenceOperations"
    )
    section = _confidence_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md ConfidenceOperations section is missing "
        f"required fragments: {missing}"
    )