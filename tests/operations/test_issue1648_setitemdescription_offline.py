#
#   test_issue1648_setitemdescription_offline.py
#
#   Offline ratchet for issue #1648: SetItemDescription MakeString write path.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lists" / "PossibilityListOperations.py"


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def test_setitemdescription_uses_makestring_before_set_string():
    text = PY.read_text(encoding="utf-8")
    assert "def SetItemDescription(self, item_or_hvo, description, wsHandle=None):" in text
    block_start = text.index("def SetItemDescription(")
    block_end = text.index("\n    # --- Hierarchy Operations ---", block_start)
    block = text[block_start:block_end]
    assert "_EnsureWriteEnabled()" in block
    assert "Description.set_String" in block
    assert "TsStringUtils.MakeString" in block
    assert "item.Description.set_String(wsHandle, description)" not in block