#
#   test_issue1689_lexsense_getimportresidue_wshandle_offline.py
#
#   Offline ratchet for issue #1689: LexSenseOperations.GetImportResidue honors
#   wsHandle for bare ITsString ImportResidue.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.py"


def test_getimportresidue_accepts_wshandle_and_filters_run_ws():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetImportResidue(")
    end = text.index("\n    @OperationsMethod\n    def SetImportResidue", start)
    block = text[start:end]
    assert "wsHandle=None" in block
    assert "wsHandle = self.__WSHandleAnalysis(wsHandle)" in block
    assert "get_Properties(0).GetIntPropValues(1, 0)" in block
    assert "run_ws != wsHandle" in block
    assert "#1689" in block


def test_getimportresidue_live_gate_module_exists():
    live = (
        REPO
        / "tests"
        / "operations"
        / "test_issue1689_lexsense_getimportresidue_wshandle_live.py"
    )
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetImportResidue" in body
    assert "SetImportResidue" in body


def test_pyi_getimportresidue_wshandle_optional():
    pyi = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.pyi"
    assert (
        "def GetImportResidue(self, sense_or_hvo: Any, wsHandle: Any = None)"
        in pyi.read_text(encoding="utf-8")
    )