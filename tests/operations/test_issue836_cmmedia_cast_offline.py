#
#   test_issue836_cmmedia_cast_offline.py
#
#   Offline check for issue #836: the CmMedia cast keeps its live gate.
#   (The source ratchet on lcm_casting's hand-kept table went with the
#   table; the interface is now derived from ClassName, decision 02.)
#
#   Copyright 2026
#

from pathlib import Path

_LIVE_GATE = (
    Path(__file__).resolve().parent / "test_issue836_cmmedia_cast_live.py"
)


class TestIssue836CmMediaCastOffline:
    def test_live_gate_module_exists(self):
        assert _LIVE_GATE.is_file(), "missing live gate module for #836"
        body = _LIVE_GATE.read_text(encoding="utf-8")
        assert "requires_live_project" in body
        assert "cast_to_concrete" in body
        assert "MediaFileRA" in body
