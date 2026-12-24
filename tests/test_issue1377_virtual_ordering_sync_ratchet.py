#
#   test_issue1377_virtual_ordering_sync_ratchet.py
#
#   Source ratchet for VirtualOrdering sync surface (issue #1377).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OPS = REPO / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"


def test_virtual_ordering_sync_methods_contract():
    text = OPS.read_text(encoding="utf-8")
    for token in (
        "def GetSyncableProperties",
        "def ApplySyncableProperties",
        "MemberGuids",
        "ItemsRS",
        "issue #1377",
    ):
        assert token in text, f"missing {token!r} in VirtualOrderingOperations.py"