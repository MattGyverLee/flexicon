#
#   test_issue1646_semanticdomain_makestring_offline.py
#
#   Offline ratchet for issue #1646: SetDescription uses MakeString.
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


def test_setdescription_uses_makestring_before_set_string():
    text = PY.read_text(encoding="utf-8")
    block_start = text.index("def SetDescription(")
    block_end = text.index("\n    @OperationsMethod\n    def GetAbbreviation", block_start)
    block = text[block_start:block_end]
    assert "TsStringUtils.MakeString" in block
    assert "Description.set_String(wsHandle, mkstr)" in block