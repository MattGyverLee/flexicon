#
#   test_issue1283_function_reference_832_offline.py
#
#   Offline ratchet for #1283: FUNCTION_REFERENCE documents
#   ConstChartClauseMarkerOperations #832 dependent-clause contract.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_MARKER = "### ConstChartClauseMarkerOperations"

_REQUIRED = (
    "project.ConstChartClauseMarkers",
    "DependentClausesRS",
    "**`IConstChartRow`**",
    "issue #832",
    "no Operations helper for those fields in 4.14.0",
    "MIGRATION_GUIDE.md` #832",
    "GetDependentClauses",
    "AddDependentClause",
    "InsertDependentClause",
    "RemoveDependentClause",
    "FP_ParameterError",
)


def _const_chart_clause_section(text: str) -> str:
    start = text.index(_SECTION_MARKER)
    end = text.index("\n## Phase 10:", start)
    return text[start:end]


def test_function_reference_const_chart_clause_marker_832_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _const_chart_clause_section(text)
    missing = [frag for frag in _REQUIRED if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE ConstChartClauseMarkerOperations section missing "
        f"#1283 fragments: {missing}"
    )