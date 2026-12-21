"""
Offline ratchet for #1122: MIGRATION_GUIDE documents update_object CompareTo gates.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION = (
    "## Behaviour change: `MergeOperations.update_object` CompareTo gates (4.14.0)"
)


class TestIssue1122MigrationCompareToGatesOffline(unittest.TestCase):
    def test_migration_guide_documents_update_object_compareto_gates(self):
        text = DOC.read_text(encoding="utf-8")
        self.assertIn(_SECTION, text)
        idx = text.find(_SECTION)
        section = text[idx : idx + 6000]
        self.assertIn("#1076", section)
        self.assertIn("#1084", section)
        self.assertIn("#1082", section)
        self.assertIn("ws_map", section)
        self.assertIn("translation_guid_replacements", section)
        self.assertIn("guid_only_keys", section)
        self.assertIn("SyncEngine.sync", section)


if __name__ == "__main__":
    unittest.main()