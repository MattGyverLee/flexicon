#
#   test_issue1515_flexproject_reversal_pyi_ratchet.py
#
#   Source ratchet for FLExProject.pyi reversal accessors (issue #1515).
#
#   Copyright 2026
#

import ast
from pathlib import Path
from typing import Optional

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"
PY = REPO / "flexicon" / "code" / "FLExProject.py"


def _flexproject_property_return(pyi_path: Path, prop_name: str) -> Optional[str]:
    tree = ast.parse(pyi_path.read_text(encoding="utf-8"), filename=str(pyi_path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == prop_name:
                    if item.returns is None:
                        return None
                    return ast.unparse(item.returns).strip()
    raise AssertionError(f"FLExProject.{prop_name} not found in {pyi_path}")


def _flexproject_has_property(py_path: Path, prop_name: str) -> bool:
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            return any(
                isinstance(item, ast.FunctionDef) and item.name == prop_name
                for item in node.body
            )
    raise AssertionError(f"FLExProject class not found in {py_path}")


def test_pyi_does_not_import_phantom_reversal_operations_module():
    src = PYI.read_text(encoding="utf-8")
    assert "ReversalOperations" not in src, (
        "FLExProject.pyi must not reference the nonexistent ReversalOperations "
        "module or class"
    )


def test_pyi_types_reversal_indexes_accessor():
    assert _flexproject_property_return(PYI, "ReversalIndexes") == (
        "ReversalIndexOperations"
    )


def test_pyi_types_reversal_entries_accessor():
    assert _flexproject_property_return(PYI, "ReversalEntries") == (
        "ReversalIndexEntryOperations"
    )


def test_pyi_has_no_phantom_reversal_accessor():
    assert not _flexproject_has_property(PY, "Reversal"), (
        "runtime FLExProject must not expose Reversal (test precondition)"
    )
    tree = ast.parse(PYI.read_text(encoding="utf-8"), filename=str(PYI))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            names = {
                item.name
                for item in node.body
                if isinstance(item, ast.FunctionDef)
            }
            assert "Reversal" not in names, (
                "FLExProject.pyi must not declare project.Reversal; runtime "
                "has no such accessor"
            )
            return
    raise AssertionError("FLExProject class not found in stub")