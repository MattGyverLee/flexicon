#
#   test_issue1431_morph_rule_operations_pyi_ratchet.py
#
#   Source ratchet for MorphRuleOperations.pyi (issue #1431).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Grammar" / "MorphRuleOperations.py"
PYI = REPO / "flexicon" / "code" / "Grammar" / "MorphRuleOperations.pyi"

PHANTOM_NAMES = frozenset({"Find", "Exists", "Create", "GetGUID", "__getattr__"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "MorphRuleOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"MorphRuleOperations class not found in {path}")


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_template_phantoms():
    stub = _public_method_names(PYI)
    found = sorted(PHANTOM_NAMES & stub)
    assert not found, (
        f"MorphRuleOperations.pyi must not list generic template methods {found}; "
        "runtime exposes specialized creators and rule helpers instead"
    )