#
#   test_issue1565_media_renamemediafile_pyi_ratchet.py
#
#   Source ratchet for MediaOperations.RenameMediaFile return type (#1565).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "Shared" / "MediaOperations.pyi"
PY = REPO / "flexicon" / "code" / "Shared" / "MediaOperations.py"


def test_renamemediafile_pyi_returns_str_not_none():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def RenameMediaFile(self, media_or_hvo: Any, new_filename: Any) -> str: ..."
        in pyi
    ), "RenameMediaFile stub must annotate str return (#1565)"
    segment = pyi.split("RenameMediaFile", 1)[1].split("...", 1)[0]
    assert "-> None" not in segment, "RenameMediaFile must not be annotated -> None"


def test_renamemediafile_runtime_documents_str_return():
    py = PY.read_text(encoding="utf-8")
    assert "def RenameMediaFile(self, media_or_hvo, new_filename):" in py
    block = py.split("def RenameMediaFile", 1)[1].split("\n    @OperationsMethod", 1)[0]
    assert "Returns:\n            str:" in block
    assert "return new_internal_path" in block