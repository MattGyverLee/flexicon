#
#   test_issue1638_semanticdomain_questions_apply_offline.py
#
#   Offline ratchet for issue #1638: SemanticDomainOperations
#   ApplySyncableProperties applies Questions sync props.
#
#   Copyright 2026
#

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"
PYI = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.pyi"
SYNC_RATCHET = REPO / "tests" / "test_ratchet_sync_completeness.py"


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


def test_applysyncableproperties_rebuilds_questionsos():
    text = PY.read_text(encoding="utf-8")
    assert "def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):" in text
    block_start = text.index("def ApplySyncableProperties(")
    block_end = text.index("\n    def __ApplyQuestionsSyncDict(", block_start)
    block = text[block_start:block_end]
    assert '"Questions"' in block or "'Questions'" in block
    assert "super().ApplySyncableProperties" in block

    helper_start = text.index("def __ApplyQuestionsSyncDict(")
    helper_end = text.index("\n    def __NameCandidates(", helper_start)
    helper = text[helper_start:helper_end]
    assert "ICmDomainQFactory" in helper
    assert "QuestionsOS.RemoveAt" in helper
    assert 'blob.split("\\n")' in helper or "blob.split('\\n')" in helper


def test_sync_completeness_no_longer_allowlists_questions_drop():
    ratchet = SYNC_RATCHET.read_text(encoding="utf-8")
    assert (
        '"SemanticDomainOperations",\n        "Questions",\n        "get",'
        not in ratchet
    )
    assert (
        '"SemanticDomainOperations",\n        "QuestionsOS",\n        "duplicate",'
        not in ratchet
    )


def test_runtime_pyi_public_methods_match():
    runtime = _public_method_names(PY)
    stub = _public_method_names(PYI)
    missing = runtime - stub
    extra = stub - runtime
    assert not missing, f"pyi missing public methods: {sorted(missing)}"
    assert not extra, f"pyi documents non-runtime methods: {sorted(extra)}"