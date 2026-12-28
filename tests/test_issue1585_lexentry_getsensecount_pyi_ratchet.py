#
#   test_issue1585_lexentry_getsensecount_pyi_ratchet.py
#
#   Offline ratchet: LexEntryOperations.GetSenseCount stub returns int (#1585).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexEntryOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "LexEntryOperations.pyi"


def _method_returns(path: Path, class_name: str, method_name: str) -> str | None:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if item.name == method_name and item.returns is not None:
                        return ast.unparse(item.returns).strip()
    return None


def test_runtime_exposes_get_sense_count():
    tree = ast.parse(PY.read_text(encoding="utf-8"), filename=str(PY))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "LexEntryOperations":
            names = {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            assert "GetSenseCount" in names
            return
    raise AssertionError("LexEntryOperations not found")


def test_pyi_get_sense_count_returns_int():
    annotation = _method_returns(PYI, "LexEntryOperations", "GetSenseCount")
    assert annotation == "int", (
        f"LexEntryOperations.pyi GetSenseCount must annotate -> int, got {annotation!r}"
    )