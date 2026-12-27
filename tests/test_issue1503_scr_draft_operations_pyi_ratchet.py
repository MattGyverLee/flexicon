#
#   test_issue1503_scr_draft_operations_pyi_ratchet.py
#
#   Source ratchet for ScrDraftOperations.pyi (issue #1503).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Scripture" / "ScrDraftOperations.py"
PYI = REPO / "flexicon" / "code" / "Scripture" / "ScrDraftOperations.pyi"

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
        if isinstance(node, ast.ClassDef) and node.name == "ScrDraftOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"ScrDraftOperations class not found in {path}")


def test_pyi_stub_file_exists():
    assert PYI.is_file(), (
        "ScrDraftOperations.pyi must exist beside ScrDraftOperations.py"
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
        f"ScrDraftOperations.pyi must not list {sorted(bad)}; "
        "declare only the ScrDraftOperations runtime surface"
    )


def test_pyi_has_no_catch_all_getattr():
    src = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in src, (
        "ScrDraftOperations.pyi must not declare __getattr__; list real APIs"
    )