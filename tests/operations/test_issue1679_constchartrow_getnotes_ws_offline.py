#
#   test_issue1679_constchartrow_getnotes_ws_offline.py
#
#   Offline ratchet for issue #1679: ConstChartRowOperations.GetNotes honors ws
#   for bare ITsString Notes runs.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Discourse" / "ConstChartRowOperations.py"


def test_getnotes_compares_run_ws_to_resolved_wshandle():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetNotes(")
    end = text.index("\n    @OperationsMethod\n    def SetNotes", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(ws)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(row.Notes)" in block


def test_getnotes_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1679_constchartrow_getnotes_ws_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetNotes" in body
    assert "SetNotes" in body