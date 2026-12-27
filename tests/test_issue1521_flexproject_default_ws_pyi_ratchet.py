#
#   test_issue1521_flexproject_default_ws_pyi_ratchet.py
#
#   Source ratchet for FLExProject.pyi default WS surface (issue #1521).
#
#   Copyright 2026
#

import ast
from pathlib import Path
from typing import Dict, Optional

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"
PY = REPO / "flexicon" / "code" / "FLExProject.py"

# Pinned in #1521: default vernacular/analysis WS API absent from stub on main.
_EXPECTED: Dict[str, Optional[str]] = {
    "DefaultVernacularWs": "int",
    "DefaultAnalysisWs": "int",
    "GetDefaultVernacularWS": "Tuple[str, str]",
    "GetDefaultAnalysisWS": "Tuple[str, str]",
    "GetDefaultVernacularWSHandle": "int",
    "GetDefaultAnalysisWSHandle": "int",
}


def _flexproject_member_returns(path: Path) -> Dict[str, Optional[str]]:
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


def _flexproject_has_defs(path: Path, names: set) -> set:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            found = {
                item.name
                for item in node.body
                if isinstance(item, ast.FunctionDef) and item.name in names
            }
            return names - found
    raise AssertionError(f"FLExProject class not found in {path}")


def test_runtime_exposes_default_ws_members():
    missing = _flexproject_has_defs(PY, set(_EXPECTED))
    assert not missing, f"test precondition: runtime missing {sorted(missing)}"


def test_pyi_declares_default_ws_with_return_types():
    pyi_returns = _flexproject_member_returns(PYI)
    mismatches = []
    for name, expected in sorted(_EXPECTED.items()):
        actual = pyi_returns.get(name)
        if actual != expected:
            mismatches.append(f"{name}: expected {expected!r}, got {actual!r}")
    assert not mismatches, "FLExProject.pyi default WS returns:\n  " + "\n  ".join(
        mismatches
    )