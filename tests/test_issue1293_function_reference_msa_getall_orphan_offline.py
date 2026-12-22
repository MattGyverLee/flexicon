#
#   test_issue1293_function_reference_msa_getall_orphan_offline.py
#
#   Pins MSA read/orphan helpers in docs/FUNCTION_REFERENCE.md (issue #1293).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### MSAOperations (`project.MSA`)"
_SECTION_END = "### PhonologicalRuleOperations (`project.PhonRules`)"

_REQUIRED_FRAGMENTS = (
    ("GetAll entry", "`project.MSA.GetAll(entry_or_hvo=None)`"),
    ("GetAll LCM", "MorphoSyntaxAnalysesOC"),
    ("GetAll collection", "MSACollection"),
    ("RemoveOrphaned entry", "`project.MSA.RemoveOrphaned(entry=None, progress=None)`"),
    ("RemoveOrphaned sense ref", "MorphoSyntaxAnalysisRA"),
    ("RemoveOrphaned bundle ref", "IWfiMorphBundle.MsaRA"),
    ("RemoveOrphaned result", "RemoveOrphanedResult"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_operations_getall_and_remove_orphaned_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"issue #1293 fragments: {missing}"
    )