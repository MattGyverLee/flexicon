#
#   test_issue1461_etymology_operations_pyi_ratchet.py
#
#   Source ratchet for EtymologyOperations.pyi (issue #1461).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Lexicon" / "EtymologyOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "EtymologyOperations.pyi"

PHANTOM_NAMES = frozenset({"Find", "Exists", "GetGUID", "GetName", "SetName"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "EtymologyOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"EtymologyOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_lookup():
    stub = _public_method_names(PYI)
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"EtymologyOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}; "
        "use GetAll/Create and GetGuid for etymology identity"
    )


def test_pyi_has_no_catch_all_getattr():
    src = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in src, (
        "EtymologyOperations.pyi must not declare __getattr__; list real APIs"
    )