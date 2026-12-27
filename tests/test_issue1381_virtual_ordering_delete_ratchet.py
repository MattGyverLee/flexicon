#
#   test_issue1381_virtual_ordering_delete_ratchet.py
#
#   Source ratchet for VirtualOrdering Delete (issue #1381).
#   No flexicon import -- safe on Linux CI without FieldWorks.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OPS = REPO / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"


def test_virtual_ordering_delete_contract():
    text = OPS.read_text(encoding="utf-8")
    for token in (
        "def Delete(self, virtual_ordering_or_hvo):",
        "_locate_in_repository",
        'Delete VirtualOrdering',
        ".Delete()",
        "VirtualOrdering not found in project",
    ):
        assert token in text, f"missing {token!r} in VirtualOrderingOperations.py"