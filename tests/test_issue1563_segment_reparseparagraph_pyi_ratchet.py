#
#   test_issue1563_segment_reparseparagraph_pyi_ratchet.py
#
#   Source ratchet for SegmentOperations.ReparseParagraph return type (#1563).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.pyi"
PY = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.py"


def test_reparseparagraph_pyi_returns_collection_not_none():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def ReparseParagraph(self, paragraph_or_hvo: Any) -> Any: ..."
        in pyi
    ), "ReparseParagraph stub must annotate a non-None return (#1563)"
    segment = pyi.split("ReparseParagraph", 1)[1].split("...", 1)[0]
    assert "-> None" not in segment, "ReparseParagraph must not be annotated -> None"


def test_reparseparagraph_runtime_returns_segments_os():
    py = PY.read_text(encoding="utf-8")
    assert "return para.SegmentsOS" in py
    assert "SegmentsOS collection" in py