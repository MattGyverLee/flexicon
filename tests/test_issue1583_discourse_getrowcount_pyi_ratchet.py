#
#   test_issue1583_discourse_getrowcount_pyi_ratchet.py
#
#   Offline ratchet: DiscourseOperations.GetRowCount stub returns int (#1583).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "TextsWords" / "DiscourseOperations.py"
PYI = REPO / "flexicon" / "code" / "TextsWords" / "DiscourseOperations.pyi"


def _method_returns(path: Path, method_name: str) -> str | None:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "DiscourseOperations":
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if item.name == method_name and item.returns is not None:
                        return ast.unparse(item.returns).strip()
    return None


def test_runtime_exposes_getrowcount():
    tree = ast.parse(PY.read_text(encoding="utf-8"), filename=str(PY))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "DiscourseOperations":
            names = {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            assert "GetRowCount" in names
            return
    raise AssertionError("DiscourseOperations not found")


def test_pyi_getrowcount_returns_int():
    annotation = _method_returns(PYI, "GetRowCount")
    assert annotation == "int", (
        f"DiscourseOperations.pyi GetRowCount must annotate -> int, got {annotation!r}"
    )