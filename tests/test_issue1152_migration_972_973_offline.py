"""
Offline ratchet for #1152: MIGRATION_GUIDE documents 4.14.0
HierarchicalImporter source order (#972) and source GUID retention (#973).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "hierarchical import keeps source order and GUIDs (#972, #973, 4.14.0)"
)


class TestIssue1152Migration972973Offline(unittest.TestCase):
    def test_migration_guide_documents_hierarchical_import_order_and_guids(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("get_import_order", tail)
        self.assertIn("HierarchicalImporter", tail)
        self.assertIn("guid=", tail)


if __name__ == "__main__":
    unittest.main()