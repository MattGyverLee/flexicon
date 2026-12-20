"""Offline ratchet for #1198: #1064 SyncEngine compare ws_map migration section."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "`SyncEngine` forwards `ws_map` on compare (issue #1064, 4.14.0)"
)


class TestIssue1198Migration1064WsMapOffline(unittest.TestCase):
    def test_migration_guide_documents_1064_compare_ws_map(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("DiffEngine.compare", tail)
        self.assertIn("SyncEngine.sync", tail)
        self.assertIn("ws_map", tail)
        self.assertIn("#1064", tail)
        self.assertIn("#1114", tail)
        self.assertIn("#1074", tail)
        self.assertIn("test_issue1064_sync_engine_compare_ws_map_offline.py", tail)


if __name__ == "__main__":
    unittest.main()