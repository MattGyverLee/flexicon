#
#   test_issue1399_annotation_def_operations_pyi_ratchet.py
#
#   Source ratchet for AnnotationDefOperations.pyi (issue #1399).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "System" / "AnnotationDefOperations.py"
PYI = REPO / "flexicon" / "code" / "System" / "AnnotationDefOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "AnnotationDefOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"AnnotationDefOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_getguid():
    stub = _public_method_names(PYI)
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"AnnotationDefOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}; "
        "use GetGuid"
    )