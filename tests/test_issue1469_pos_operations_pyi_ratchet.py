#
#   test_issue1469_pos_operations_pyi_ratchet.py
#
#   Source ratchet for POSOperations.pyi (issue #1469).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Grammar" / "POSOperations.py"
PYI = REPO / "flexicon" / "code" / "Grammar" / "POSOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID", "GetDescription", "SetDescription"})
STALE_NAMES = frozenset({"GetSubPOS", "CreateSubPOS"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "POSOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"POSOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_lookup():
    stub = _public_method_names(PYI)
    bad = PHANTOM_NAMES & stub
    assert not bad, (
        f"POSOperations.pyi must not list {sorted(bad)}; "
        "use Find for POS lookup and runtime accessors for descriptions"
    )


def test_pyi_does_not_advertise_stale_subpos_names():
    stub = _public_method_names(PYI)
    bad = STALE_NAMES & stub
    assert not bad, (
        f"POSOperations.pyi must not list {sorted(bad)}; "
        "use GetSubcategories / AddSubcategory"
    )


def test_pyi_has_no_catch_all_getattr():
    src = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in src, (
        "POSOperations.pyi must not declare __getattr__; list real APIs"
    )