#
#   test_issue1445_wfi_analysis_operations_pyi_ratchet.py
#
#   Source ratchet for WfiAnalysisOperations.pyi (issue #1445).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "TextsWords" / "WfiAnalysisOperations.py"
PYI = REPO / "flexicon" / "code" / "TextsWords" / "WfiAnalysisOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID", "GetName", "SetName"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "WfiAnalysisOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"WfiAnalysisOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_name_or_getguid():
    stub = _public_method_names(PYI)
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"WfiAnalysisOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}; "
        "use GetGuid and analysis APIs"
    )


def test_pyi_has_no_catch_all_getattr():
    body = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in body