"""
Offline ratchet for #1144: MIGRATION_GUIDE documents 4.14.0
VariantOperations.Delete EntryRefsOS membership behaviour.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "VariantOperations.Delete` rejects orphans (4.14.0)"


class TestIssue1144MigrationVariantDeleteOffline(unittest.TestCase):
    def test_migration_guide_documents_variant_delete_membership(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 3500]
        self.assertIn("EntryRefsOS", tail)
        self.assertIn("FP_ParameterError", tail)
        self.assertIn("Silent no-op", tail)


if __name__ == "__main__":
    unittest.main()