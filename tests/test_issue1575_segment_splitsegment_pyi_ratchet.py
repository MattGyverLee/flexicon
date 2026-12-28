#
#   test_issue1575_segment_splitsegment_pyi_ratchet.py
#
#   Source ratchet for SegmentOperations.SplitSegment return type (#1575).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.pyi"
PY = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.py"


def test_splitsegment_pyi_returns_two_tuple():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def SplitSegment(\n"
        "        self, segment_or_hvo: Any, offset_within_segment: int\n"
        "    ) -> Tuple[Any, Any]: ..."
        in pyi
    ), "SplitSegment stub must annotate Tuple[Any, Any] (#1575)"
    tail = pyi.split("SplitSegment", 1)[1].split("...", 1)[0]
    assert "-> None" not in tail


def test_splitsegment_runtime_returns_segment_pair():
    py = PY.read_text(encoding="utf-8")
    assert "return (seg, new_seg)" in py
    assert "tuple: (seg, new_seg)" in py