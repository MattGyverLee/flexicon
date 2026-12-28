#
#   test_issue1579_possibility_item_compareto_pyi_ratchet.py
#
#   Source ratchet for PossibilityItemOperations.CompareTo (issue #1579).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "Lists" / "possibility_item_base.pyi"
PY = REPO / "flexicon" / "code" / "Lists" / "possibility_item_base.py"


def _method_return_annotation(pyi_path: Path, class_name: str, method_name: str) -> str:
    tree = ast.parse(pyi_path.read_text(encoding="utf-8"), filename=str(pyi_path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == method_name:
                    assert item.returns is not None
                    return ast.unparse(item.returns).strip()
    raise AssertionError(f"{class_name}.{method_name} not found in {pyi_path}")


def test_pyi_compareto_returns_int():
    assert (
        _method_return_annotation(
            PYI, "PossibilityItemOperations", "CompareTo"
        )
        == "int"
    )


def test_runtime_compareto_docstring_documents_int_return():
    tree = ast.parse(PY.read_text(encoding="utf-8"), filename=str(PY))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "PossibilityItemOperations":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == "CompareTo":
                    doc = ast.get_docstring(item) or ""
                    assert "int" in doc
                    assert "-1" in doc and "1" in doc
                    return
    raise AssertionError("PossibilityItemOperations.CompareTo not found in runtime")