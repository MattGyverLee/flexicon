#
#   test_issue1389_custom_field_operations_pyi_ratchet.py
#
#   Source ratchet for CustomFieldOperations.pyi (issue #1389).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "System" / "CustomFieldOperations.py"
PYI = REPO / "flexicon" / "code" / "System" / "CustomFieldOperations.pyi"

PHANTOM_NAMES = frozenset({"Find", "Create", "Delete"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "CustomFieldOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"CustomFieldOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_crud_names():
    stub = _public_method_names(PYI)
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"CustomFieldOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}; "
        "use FindField/CreateField/DeleteField"
    )