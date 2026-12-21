"""
Offline ratchet for #1160: MIGRATION_GUIDE documents 4.14.0 collection
membership centralization (#893).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "collection membership is HVO-based (#893, 4.14.0)"


class TestIssue1160MigrationCollectionMembershipOffline(unittest.TestCase):
    def test_migration_guide_documents_collection_membership(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("collection_membership.Members", tail)
        self.assertIn("_Members", tail)
        self.assertIn("EntryRefsOS", tail)
        self.assertIn("FP_ParameterError", tail)
        self.assertIn("VariantOperations.Delete", tail)


if __name__ == "__main__":
    unittest.main()