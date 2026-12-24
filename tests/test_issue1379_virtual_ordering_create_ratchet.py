#
#   test_issue1379_virtual_ordering_create_ratchet.py
#
#   Source ratchet for VirtualOrdering Create (issue #1379).
#   No flexicon import -- safe on Linux CI without FieldWorks.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OPS = REPO / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"


def test_virtual_ordering_create_contract():
    text = OPS.read_text(encoding="utf-8")
    for token in (
        "IVirtualOrderingFactory",
        "def Create(self, source, field, guid=None):",
        "SourceRA",
        "already exists for field",
    ):
        assert token in text, f"missing {token!r} in VirtualOrderingOperations.py"