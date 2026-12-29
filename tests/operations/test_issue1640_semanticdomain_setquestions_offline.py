#
#   test_issue1640_semanticdomain_setquestions_offline.py
#
#   Offline ratchet for issue #1640: SemanticDomainOperations.SetQuestions.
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


def test_setquestions_method_present_and_rebuilds_questionsos():
    text = PY.read_text(encoding="utf-8")
    assert "def SetQuestions(self, domain_or_hvo, questions, wsHandle=None):" in text
    block_start = text.index("def SetQuestions(")
    block_end = text.index("\n    @OperationsMethod\n    def GetOcmCodes", block_start)
    block = text[block_start:block_end]
    assert "_EnsureWriteEnabled()" in block
    assert "ICmDomainQFactory" in block
    assert "QuestionsOS.Add" in block
    assert "Question.set_String" in block
    assert '_TransactionCM("Set semantic domain questions")' in block


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"