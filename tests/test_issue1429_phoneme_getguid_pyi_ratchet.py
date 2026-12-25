#
#   test_issue1429_phoneme_getguid_pyi_ratchet.py
#
#   Offline ratchet for PhonemeOperations.GetGuid and .pyi parity (#1429).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "Grammar" / "PhonemeOperations.py"
PYI = REPO / "flexicon" / "code" / "Grammar" / "PhonemeOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID", "SetName", "__getattr__"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "PhonemeOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"PhonemeOperations class not found in {path}")


def test_runtime_exposes_getguid():
    runtime = _public_method_names(PY)
    assert "GetGuid" in runtime


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"


def test_pyi_does_not_advertise_phantom_members():
    stub = _public_method_names(PYI)
    assert PHANTOM_NAMES.isdisjoint(stub), (
        f"PhonemeOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}"
    )