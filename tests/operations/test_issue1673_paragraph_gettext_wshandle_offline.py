#
#   test_issue1673_paragraph_gettext_wshandle_offline.py
#
#   Offline ratchet for issue #1673: ParagraphOperations.GetText honors wsHandle
#   for bare ITsString Contents.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "TextsWords" / "ParagraphOperations.py"


def test_gettext_compares_run_ws_to_resolved_wshandle():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetText(")
    end = text.index("\n    @OperationsMethod\n    def SetText", start)
    block = text[start:end]
    assert "wsHandle = self.__WSHandle(wsHandle)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "self._ReadTsString(para_obj.Contents)" in block
    assert "para_obj.Contents.Text" not in block


def test_gettext_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1673_paragraph_gettext_wshandle_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetText" in body
    assert "SetText" in body