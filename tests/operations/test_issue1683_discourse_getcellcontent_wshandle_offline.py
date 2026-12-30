#
#   test_issue1683_discourse_getcellcontent_wshandle_offline.py
#
#   Offline ratchet for issue #1683: GetCellContent bare ITsString honors wsHandle.
#
#   Copyright 2026
#

from pathlib import Path

PY = (
    Path(__file__).resolve().parents[2]
    / "flexicon"
    / "code"
    / "TextsWords"
    / "DiscourseOperations.py"
)


def test_bare_tsstring_helper_compares_run_ws():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def _BareTsStringTextForWs(")
    end = text.index("\n    @OperationsMethod\n    def GetCellContent", start)
    block = text[start:end]
    assert "GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(tss)" in block
    assert "#1683" in block


def test_getcellcontent_fallbacks_use_bare_helper():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetCellContent(")
    end = text.index("\n    # --- Utility Operations ---", start)
    block = text[start:end]
    assert block.count("_BareTsStringTextForWs(") >= 2
    assert "#1683" in block


def test_getcellcontent_live_gate_module_exists():
    live = (
        Path(__file__).resolve().parents[2]
        / "tests"
        / "operations"
        / "test_issue1683_discourse_getcellcontent_wshandle_live.py"
    )
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetCellContent" in body
    assert "SetCellContent" in body