#
#   test_issue1659_lexsense_find_wshandle_offline.py
#
#   Offline ratchet for issue #1659: LexSenseOperations.Find WS helper.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.py"


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def _find_method_block(text: str) -> str:
    block_start = text.index("def Find(")
    block_end = text.index("\n    @OperationsMethod\n    def GetGloss", block_start)
    return text[block_start:block_end]


def test_find_uses_wshandle_analysis_not_missing_wshandle():
    text = PY.read_text(encoding="utf-8")
    block = _find_method_block(text)
    assert "__WSHandleAnalysis(wsHandle)" in block
    assert "__WSHandle(wsHandle)" not in block