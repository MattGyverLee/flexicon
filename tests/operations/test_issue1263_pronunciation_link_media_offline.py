#
#   test_issue1263_pronunciation_link_media_offline.py
#
#   Offline guards for issue #1263: PronunciationOperations.LinkMediaFile wraps
#   catalog ICmFile in ICmMedia (issue #828 parity with DataNotebook #1259).
#
#   Copyright 2026
#

from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_OPS = _REPO / "flexicon" / "code" / "Lexicon" / "PronunciationOperations.py"


def test_issue1263_link_media_file_present():
    text = _OPS.read_text(encoding="utf-8")
    assert "def LinkMediaFile" in text
    assert "Link pronunciation catalog media" in text
    assert "new_media.MediaFileRA = catalog_file" in text
    assert "__FindOwnedMedia(pronunciation, media_file)" in text