#
#   test_issue1567_pronunciation_movemediafile_pyi_ratchet.py
#
#   Source ratchet for PronunciationOperations.MoveMediaFile return type (#1567).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "Lexicon" / "PronunciationOperations.pyi"
PY = REPO / "flexicon" / "code" / "Lexicon" / "PronunciationOperations.py"


def test_movemediafile_pyi_returns_bool_not_none():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def MoveMediaFile(\n"
        "        self,\n"
        "        media: Any,\n"
        "        from_pronunciation_or_hvo: Any,\n"
        "        to_pronunciation_or_hvo: Any,\n"
        "    ) -> bool: ..."
        in pyi
    ), "MoveMediaFile stub must annotate bool return (#1567)"
    tail = pyi.split("MoveMediaFile", 1)[1].split("GetLocation", 1)[0]
    assert "-> None" not in tail, "MoveMediaFile must not be annotated -> None"


def test_movemediafile_runtime_documents_bool_return():
    py = PY.read_text(encoding="utf-8")
    block = py.split("def MoveMediaFile(self, media, from_pronunciation_or_hvo, to_pronunciation_or_hvo):", 1)[1]
    block = block.split("\n    @OperationsMethod", 1)[0]
    assert "bool: True if media was successfully moved" in block
    assert "return False" in block and "return True" in block