#
#   test_issue1675_scrsection_getheading_wshandle_offline.py
#
#   Offline ratchet for issue #1675: ScrSectionOperations.GetHeading honors wsHandle
#   for bare ITsString heading Contents.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Scripture" / "ScrSectionOperations.py"


def test_getheading_compares_run_ws_to_resolved_wshandle():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetHeading(")
    end = text.index("\n    @OperationsMethod\n    def SetHeading", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(wsHandle)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(para.Contents)" in block
    assert "para.Contents.Text" not in block


def test_getheading_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1675_scrsection_getheading_wshandle_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetHeading" in body
    assert "SetHeading" in body