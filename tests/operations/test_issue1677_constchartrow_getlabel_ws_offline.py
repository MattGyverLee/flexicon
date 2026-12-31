#
#   test_issue1677_constchartrow_getlabel_ws_offline.py
#
#   Offline ratchet for issue #1677: ConstChartRowOperations.GetLabel honors ws
#   for bare ITsString Label runs.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Discourse" / "ConstChartRowOperations.py"


def test_getlabel_compares_run_ws_to_resolved_wshandle():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetLabel(")
    end = text.index("\n    @OperationsMethod\n    def SetLabel", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(ws)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(row.Label)" in block


def test_getlabel_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1677_constchartrow_getlabel_ws_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetLabel" in body
    assert "SetLabel" in body