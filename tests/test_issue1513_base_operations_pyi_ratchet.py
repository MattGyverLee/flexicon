#
#   test_issue1513_base_operations_pyi_ratchet.py
#
#   Source ratchet for BaseOperations.pyi (issue #1513).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "BaseOperations.py"
PYI = REPO / "flexicon" / "code" / "BaseOperations.pyi"

PHANTOM_NAMES = frozenset(
    {
        "GetAll",
        "Find",
        "Exists",
        "Create",
        "Delete",
        "GetName",
        "SetName",
        "GetAbbreviation",
        "SetAbbreviation",
        "GetDescription",
        "SetDescription",
        "GetGUID",
    }
)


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
    raise AssertionError(f"{class_name} class not found in {path}")


def test_pyi_stub_file_exists():
    assert PYI.is_file(), "BaseOperations.pyi must exist beside BaseOperations.py"


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY, "BaseOperations")
    stub = _public_method_names(PYI, "BaseOperations")
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_template_members():
    stub = _public_method_names(PYI, "BaseOperations")
    bad = PHANTOM_NAMES & stub
    assert not bad, (
        f"BaseOperations.pyi must not list {sorted(bad)}; "
        "declare only the BaseOperations runtime surface"
    )


def test_pyi_has_no_catch_all_getattr():
    src = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in src, (
        "BaseOperations.pyi must not declare __getattr__; list real APIs"
    )