#
#   test_issue1373_virtual_ordering_ratchet.py
#
#   Source ratchet for VirtualOrdering read surface (issue #1373).
#   No flexicon import -- safe on Linux CI without FieldWorks.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OPS = REPO / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"
FLEX = REPO / "flexicon" / "code" / "FLExProject.py"


def test_virtual_ordering_operations_file_contract():
    text = OPS.read_text(encoding="utf-8")
    for token in (
        "IVirtualOrderingRepository",
        "def GetAll",
        "def GetDescriptor",
        "def GetBySource",
        "SourceRA",
        "ItemsRS",
    ):
        assert token in text, f"missing {token!r} in VirtualOrderingOperations.py"


def test_flexproject_exposes_virtual_ordering_property():
    text = FLEX.read_text(encoding="utf-8")
    assert "def VirtualOrdering(self):" in text
    assert "VirtualOrderingOperations" in text