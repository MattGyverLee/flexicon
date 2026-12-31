#
#   test_issue1685_datanotebook_getcontent_wshandle_offline.py
#
#   Offline ratchet for issue #1685: DataNotebookOperations.GetContent honors wsHandle
#   for bare ITsString paragraph Contents.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Notebook" / "DataNotebookOperations.py"


def test_getcontent_resolves_wshandle_and_passes_to_read_helper():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetContent(")
    end = text.index("\n    @OperationsMethod\n    def SetContent", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(wsHandle)" in block
    assert "_ReadRecordContent(record, wsHandle)" in block
    assert "#1685" in block


def test_read_record_content_filters_paragraphs_by_run_ws_when_wshandle_set():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def _ReadRecordContent(")
    end = text.index("\n    def _SetRecordContent", start)
    block = text[start:end]
    assert "wsHandle is not None" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "#1685" in block


def test_getcontent_live_gate_module_exists():
    live = (
        REPO
        / "tests"
        / "operations"
        / "test_issue1685_datanotebook_getcontent_wshandle_live.py"
    )
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetContent" in body
    assert "SetContent" in body