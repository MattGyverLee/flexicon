#
#   test_issue1427_naturalclass_setabbreviation_offline.py
#
#   Offline ratchet for issue #1427: NaturalClassOperations.SetAbbreviation.
#
#   Copyright 2026
#

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Grammar" / "NaturalClassOperations.py"
PYI = REPO / "flexicon" / "code" / "Grammar" / "NaturalClassOperations.pyi"

PHANTOM_NAMES = frozenset({"GetGUID"})


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "NaturalClassOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"NaturalClassOperations class not found in {path}")


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def test_setabbreviation_method_present_and_writes_abbreviation_field():
    text = PY.read_text(encoding="utf-8")
    assert "def SetAbbreviation(self, nc_or_hvo, abbr, wsHandle=None):" in text
    block_start = text.index("def SetAbbreviation(")
    block_end = text.index("\n    @OperationsMethod\n    def GetPhonemes", block_start)
    block = text[block_start:block_end]
    assert "_EnsureWriteEnabled()" in block
    assert "Abbreviation.set_String" in block
    assert "FP_ParameterError" in block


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
        f"NaturalClassOperations.pyi must not list {sorted(PHANTOM_NAMES & stub)}"
    )