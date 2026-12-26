#
#   test_issue1451_phonological_rule_operations_pyi_ratchet.py
#
#   Source ratchet for PhonologicalRuleOperations.pyi (issue #1451).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Grammar" / "PhonologicalRuleOperations.py"
PYI = REPO / "flexicon" / "code" / "Grammar" / "PhonologicalRuleOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID"})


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


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY, "PhonologicalRuleOperations")
    stub = _public_method_names(PYI, "PhonologicalRuleOperations")
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_getguid():
    stub = _public_method_names(PYI, "PhonologicalRuleOperations")
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"PhonologicalRuleOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}"
    )


def test_pyi_has_no_catch_all_getattr():
    body = PYI.read_text(encoding="utf-8")
    assert "__getattr__" not in body