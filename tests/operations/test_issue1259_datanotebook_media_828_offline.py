#
#   test_issue1259_datanotebook_media_828_offline.py
#
#   Offline guards for issue #1259: DataNotebook AddMediaFile must wrap ICmFile
#   in ICmMedia before MediaFilesOS.Add (issue #828 parity).
#
#   Copyright 2026
#

from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_OPS = _REPO / "flexicon" / "code" / "Notebook" / "DataNotebookOperations.py"


def test_issue1259_add_media_uses_icmmedia_factory():
    text = _OPS.read_text(encoding="utf-8")
    assert "ICmMediaFactory" in text
    assert "MediaFilesOS holds ICmMedia (not ICmFile)" in text
    assert "new_media.MediaFileRA = target" in text
    assert "def __FindOwnedMedia" in text