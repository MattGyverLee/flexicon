#
#   test_issue1636_semanticdomain_setabbreviation_offline.py
#
#   Offline ratchet for issue #1636: SemanticDomainOperations.SetAbbreviation.
#
#   Copyright 2026
#

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.pyi"


def _public_method_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "SemanticDomainOperations":
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    raise AssertionError(f"SemanticDomainOperations class not found in {path}")


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def test_setabbreviation_method_present_and_writes_abbreviation_field():
    text = PY.read_text(encoding="utf-8")
    assert (
        "def SetAbbreviation(self, domain_or_hvo, abbreviation, wsHandle=None):"
        in text
    )
    block_start = text.index("def SetAbbreviation(")
    block_end = text.index("\n    @OperationsMethod\n    def GetNumber", block_start)
    block = text[block_start:block_end]
    assert "_EnsureWriteEnabled()" in block
    assert "Abbreviation.set_String" in block
    assert "TsStringUtils.MakeString" in block
    assert "_TransactionCM" in block


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"