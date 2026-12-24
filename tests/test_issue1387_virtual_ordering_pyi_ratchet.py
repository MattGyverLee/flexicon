#
#   test_issue1387_virtual_ordering_pyi_ratchet.py
#
#   Source ratchet for VirtualOrdering FLExProject.pyi accessor (issue #1387).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"
PY = REPO / "flexicon" / "code" / "FLExProject.py"


def test_flexproject_pyi_virtual_ordering_accessor():
    pyi = PYI.read_text(encoding="utf-8")
    for token in (
        "from .Shared.VirtualOrderingOperations import VirtualOrderingOperations",
        "def VirtualOrdering(self) -> VirtualOrderingOperations: ...",
    ):
        assert token in pyi, f"missing {token!r} in FLExProject.pyi"


def test_flexproject_runtime_exposes_virtual_ordering_property():
    py = PY.read_text(encoding="utf-8")
    assert "def VirtualOrdering(self):" in py


def test_docstring_accessor_map_types_virtual_ordering():
    from tests.test_docstring_example_ratchet import build_accessor_map

    accessors, _ = build_accessor_map()
    assert accessors.get("VirtualOrdering") == "VirtualOrderingOperations"