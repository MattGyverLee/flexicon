#
#   test_issue1559_segment_validatesegments_pyi_ratchet.py
#
#   Source ratchet for SegmentOperations.ValidateSegments return type (#1559).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.pyi"
PY = REPO / "flexicon" / "code" / "TextsWords" / "SegmentOperations.py"


def test_validatesegments_pyi_returns_dict_not_none():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def ValidateSegments(self, paragraph_or_hvo: Any) -> Dict[str, Any]: ..."
        in pyi
    ), "ValidateSegments stub must annotate a validation result dict (#1559)"
    assert "ValidateSegments" in pyi and "-> None" not in pyi.split("ValidateSegments", 1)[
        1
    ].split("...", 1)[0], (
        "ValidateSegments must not be annotated -> None"
    )


def test_validatesegments_runtime_documents_dict_return():
    py = PY.read_text(encoding="utf-8")
    assert "segment_count" in py
    assert '"valid": valid' in py