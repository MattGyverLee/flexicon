#
#   test_issue1499_const_chart_moved_text_operations_pyi_ratchet.py
#
#   Source ratchet for ConstChartMovedTextOperations.pyi (issue #1499).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Discourse" / "ConstChartMovedTextOperations.py"
PYI = REPO / "flexicon" / "code" / "Discourse" / "ConstChartMovedTextOperations.pyi"

PHANTOM_NAMES = frozenset(
    {
        "GetGUID",
        "Exists",
        "Duplicate",
        "CompareTo",
        "GetName",
        "SetName",
    }
)


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "ConstChartMovedTextOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"ConstChartMovedTextOperations class not found in {path}")


def test_pyi_stub_file_exists():
    assert PYI.is_file(), (
        "ConstChartMovedTextOperations.pyi must exist beside ConstChartMovedTextOperations.py"
    )


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_template_members():
    stub = _public_method_names(PYI)
    bad = PHANTOM_NAMES & stub
    assert not bad, (
        f"ConstChartMovedTextOperations.pyi must not list {sorted(bad)}; "
        "declare only the ConstChartMovedTextOperations runtime surface"
    )


def test_pyi_has_no_catch_all_getattr():
    src = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in src, (
        "ConstChartMovedTextOperations.pyi must not declare __getattr__; list real APIs"
    )