#
#   test_issue1652_semanticdomain_setquestions_clear_offline.py
#
#   Offline ratchet for issue #1652: SetQuestions clear loop uses MakeString.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def test_setquestions_clear_trailing_uses_makestring():
    text = PY.read_text(encoding="utf-8")
    block_start = text.index("def SetQuestions(")
    block_end = text.index("\n    @OperationsMethod\n    def GetOcmCodes", block_start)
    block = text[block_start:block_end]
    assert "TsStringUtils.MakeString" in block
    assert 'set_String(wsHandle, "")' not in block
    assert "Question.set_String(wsHandle, mkstr)" in block