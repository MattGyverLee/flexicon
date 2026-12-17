#
#   test_issue1045_ststyle_sync_offline.py
#
#   Offline ratchet for StStyleOperations (#1045). No LCM import required.
#
#   Copyright 2026
#

from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_OPS = _REPO / "flexicon" / "code" / "System" / "StStyleOperations.py"
_FLEX = _REPO / "flexicon" / "code" / "FLExProject.py"
_LIVE = (
    Path(__file__).resolve().parent / "test_issue1045_ststyle_sync_live.py"
)


class TestIssue1045StStyleSurfaceOffline:
    def test_ststyle_operations_module_defines_sync_api(self):
        assert _OPS.is_file(), "StStyleOperations.py missing"
        body = _OPS.read_text(encoding="utf-8")
        for needle in (
            "class StStyleOperations",
            "def GetSyncableProperties",
            "def ApplySyncableProperties",
            "def CopyFromStyle",
            "def FindByName",
            "IStStyleFactory",
            "issue #1045",
        ):
            assert needle in body, f"missing {needle!r} in StStyleOperations"

    def test_flexproject_exposes_ststyles(self):
        body = _FLEX.read_text(encoding="utf-8")
        assert "def StStyles(self):" in body
        assert "StStyleOperations" in body

    def test_live_gate_module_exists(self):
        assert _LIVE.is_file(), "missing live gate for #1045"
        body = _LIVE.read_text(encoding="utf-8")
        assert "requires_live_project" in body
        assert "StStyles" in body