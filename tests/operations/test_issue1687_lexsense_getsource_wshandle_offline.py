#
#   test_issue1687_lexsense_getsource_wshandle_offline.py
#
#   Offline ratchet for issue #1687: LexSenseOperations.GetSource honors wsHandle
#   for bare ITsString Source.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.py"


def test_getsource_accepts_wshandle_and_filters_run_ws():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetSource(")
    end = text.index("\n    @OperationsMethod\n    def SetSource", start)
    block = text[start:end]
    assert "wsHandle=None" in block
    assert "wsHandle = self.__WSHandleAnalysis(wsHandle)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "#1687" in block


def test_getsource_live_gate_module_exists():
    live = (
        REPO
        / "tests"
        / "operations"
        / "test_issue1687_lexsense_getsource_wshandle_live.py"
    )
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetSource" in body
    assert "SetSource" in body


def test_pyi_getsource_wshandle_optional():
    pyi = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.pyi"
    assert "def GetSource(self, sense_or_hvo: Any, wsHandle: Any = None)" in pyi.read_text(
        encoding="utf-8"
    )