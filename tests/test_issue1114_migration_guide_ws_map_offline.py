"""
Offline ratchet for #1114: MIGRATION_GUIDE documents 4.14.0 ws_map / remap migration.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION = "## New: cross-project writing-system map and translation Guid remaps (4.14.0)"


class TestIssue1114MigrationGuideWsMapOffline(unittest.TestCase):
    def test_migration_guide_documents_ws_map_and_remap_handoff(self):
        text = DOC.read_text(encoding="utf-8")
        self.assertIn(_SECTION, text)
        idx = text.find(_SECTION)
        section = text[idx : idx + 8000]
        self.assertIn("ws_map", section)
        self.assertIn("HierarchicalImporter.import_with_dependencies", section)
        self.assertIn("SyncEngine.compare", section)
        self.assertIn("engine.sync", section)
        self.assertIn("translation_guid_replacements", section)
        self.assertIn("sync_engine", section)


if __name__ == "__main__":
    unittest.main()