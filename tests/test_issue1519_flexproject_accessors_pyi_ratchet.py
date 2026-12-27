#
#   test_issue1519_flexproject_accessors_pyi_ratchet.py
#
#   Source ratchet for FLExProject.pyi lazy accessors (issue #1519).
#
#   Copyright 2026
#

import ast
from pathlib import Path
from typing import Dict, Optional, Set

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"
PY = REPO / "flexicon" / "code" / "FLExProject.py"

# Slice pinned in #1519: runtime @property accessors absent from the stub on main.
_ACCESSOR_RETURNS = {
    "PhonFeatures": "PhonFeatureOperations",
    "Strata": "StratumOperations",
    "Features": "InflectionFeatureOperations",
    "MSA": "MSAOperations",
    "LocalizedLists": "LocalizedListsOperations",
    "StStyles": "StStyleOperations",
    "ConstCharts": "ConstChartOperations",
    "ConstChartRows": "ConstChartRowOperations",
    "ConstChartWordGroups": "ConstChartWordGroupOperations",
    "ConstChartMovedText": "ConstChartMovedTextOperations",
    "ConstChartMarkers": "ConstChartMarkerOperations",
    "ConstChartCellTags": "ConstChartCellTagOperations",
    "ConstChartClauseMarkers": "ConstChartClauseMarkerOperations",
}


def _flexproject_properties(path: Path) -> Set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            return {
                item.name
                for item in node.body
                if isinstance(item, ast.FunctionDef)
            }
    raise AssertionError(f"FLExProject class not found in {path}")


def _flexproject_property_returns(path: Path) -> Dict[str, Optional[str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: Dict[str, Optional[str]] = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    if item.returns is None:
                        out[item.name] = None
                    else:
                        out[item.name] = ast.unparse(item.returns).strip()
            return out
    raise AssertionError(f"FLExProject class not found in {path}")


def test_runtime_exposes_slice_accessors():
    runtime_props = _flexproject_properties(PY)
    missing = sorted(set(_ACCESSOR_RETURNS) - runtime_props)
    assert not missing, f"test precondition: runtime missing {missing}"


def test_pyi_declares_slice_accessors_with_correct_return_types():
    pyi_returns = _flexproject_property_returns(PYI)
    mismatches = []
    for prop, expected in sorted(_ACCESSOR_RETURNS.items()):
        actual = pyi_returns.get(prop)
        if actual != expected:
            mismatches.append(f"{prop}: expected {expected!r}, got {actual!r}")
    assert not mismatches, "FLExProject.pyi accessor returns:\n  " + "\n  ".join(
        mismatches
    )