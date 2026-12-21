"""
Offline ratchet for #1158: MIGRATION_GUIDE documents 4.14.0 variant
ILexEntryRef owner-entry sync (#884 / #826).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "variant ILexEntryRef sync exports owning-entry fields (#884 / #826, 4.14.0)"
)


class TestIssue1158MigrationVariantSyncOffline(unittest.TestCase):
    def test_migration_guide_documents_variant_owner_entry_sync(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5500]
        self.assertIn("variant_entry_types_rs", tail)
        self.assertIn("LexemeForm", tail)
        self.assertIn("HomographNumber", tail)
        self.assertIn("LexEntryOperations.ApplySyncableProperties", tail)
        self.assertIn("NOT_COPIED", tail)


if __name__ == "__main__":
    unittest.main()