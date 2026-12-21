"""
Offline ratchet for #1132: MIGRATION_GUIDE documents #997 store vs active union.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "writing-system store vs active union (#997, 4.14.0)"


class TestIssue1132Migration997WsStoreOffline(unittest.TestCase):
    def test_migration_guide_documents_997_store_behaviour(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 3500]
        self.assertIn("#997", tail)
        self.assertIn("GetAllInStore", tail)
        self.assertIn("include_stored_inactive", tail)
        self.assertIn("sync-stored-writing-systems", tail)
        self.assertIn("ExistsInStore", tail)


if __name__ == "__main__":
    unittest.main()