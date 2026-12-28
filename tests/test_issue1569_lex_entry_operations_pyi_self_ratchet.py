#
#   test_issue1569_lex_entry_operations_pyi_self_ratchet.py
#
#   Source ratchet for LexEntryOperations.pyi self parameters (issue #1569).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexEntryOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "LexEntryOperations.pyi"


def _public_method_names(path: Path, class_name: str) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"{class_name} not found in {path}")


def _public_methods_missing_self(path: Path, class_name: str) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            missing = []
            for item in node.body:
                if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if item.name.startswith("_"):
                    continue
                args = [a.arg for a in item.args.args]
                if not args or args[0] != "self":
                    missing.append(item.name)
            return sorted(missing)
    raise AssertionError(f"{class_name} not found in {path}")


def test_runtime_pyi_public_methods_still_match():
    runtime = _public_method_names(PY, "LexEntryOperations")
    stub = _public_method_names(PYI, "LexEntryOperations")
    assert runtime == stub, (
        f"public method set drift: missing from stub {sorted(runtime - stub)}, "
        f"phantom in stub {sorted(stub - runtime)}"
    )


def test_pyi_instance_methods_declare_self():
    missing = _public_methods_missing_self(PYI, "LexEntryOperations")
    assert not missing, (
        "LexEntryOperations.pyi must declare self on every public instance "
        f"method; missing on: {missing}"
    )