#
#   test_issue1681_datanotebook_gettitle_wshandle_offline.py
#
#   Offline ratchet for issue #1681: DataNotebookOperations.GetTitle honors wsHandle
#   for bare ITsString Title.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Notebook" / "DataNotebookOperations.py"


def test_gettitle_compares_run_ws_to_resolved_wshandle():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetTitle(")
    end = text.index("\n    @OperationsMethod\n    def SetTitle", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(wsHandle)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(record.Title)" in block
    assert "#1681" in block


def test_gettitle_live_gate_module_exists():
    live = (
        REPO
        / "tests"
        / "operations"
        / "test_issue1681_datanotebook_gettitle_wshandle_live.py"
    )
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetTitle" in body
    assert "SetTitle" in body