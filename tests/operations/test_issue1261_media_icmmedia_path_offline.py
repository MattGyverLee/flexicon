#
#   test_issue1261_media_icmmedia_path_offline.py
#
#   Offline source ratchet for issue #1261: MediaOperations catalog path
#   helpers unwrap owned ICmMedia via MediaFileRA (#828).
#
#   Copyright 2026
#

from pathlib import Path

_LIVE_GATE = (
    Path(__file__).resolve().parent / "test_issue1261_media_icmmedia_path_live.py"
)

_SOURCE = (
    Path(__file__).resolve().parents[2]
    / "flexicon"
    / "code"
    / "Shared"
    / "MediaOperations.py"
)


class TestIssue1261MediaIcMediaPathOffline:
    def test_live_gate_module_exists(self):
        assert _LIVE_GATE.is_file(), "missing live gate module for #1261"
        body = _LIVE_GATE.read_text(encoding="utf-8")
        assert "requires_live_project" in body
        assert "GetInternalPath" in body
        assert "ICmMedia" in body or "CmMedia" in body

    def test_resolve_catalog_file_helper_and_call_sites(self):
        text = _SOURCE.read_text(encoding="utf-8")
        assert "def _ResolveCatalogFile" in text
        assert "MediaFileRA" in text
        assert "CmMedia" in text
        for needle in (
            "media = self._ResolveCatalogFile(media_or_hvo)",
            "return self._ResolveCatalogFile(media_or_hvo)",
        ):
            assert needle in text or "_ResolveCatalogFile(media_or_hvo)" in text
        assert text.count("_ResolveCatalogFile(") >= 5