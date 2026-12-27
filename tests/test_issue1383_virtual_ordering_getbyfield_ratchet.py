#
#   test_issue1383_virtual_ordering_getbyfield_ratchet.py
#
#   Source ratchet for VirtualOrdering GetByField (issue #1383).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OPS = REPO / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"


def test_virtual_ordering_getbyfield_contract():
    text = OPS.read_text(encoding="utf-8")
    for token in (
        "def GetByField",
        "field cannot be empty",
        "GetByField(source_obj, field_name)",
    ):
        assert token in text, f"missing {token!r} in VirtualOrderingOperations.py"