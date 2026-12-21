"""
Offline ratchet for #1142: MIGRATION_GUIDE documents 4.14.0 Phonemes.Create
initial code behaviour.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "Phonemes.Create()` seeds the first code (4.14.0)"


class TestIssue1142MigrationPhonemeCreateOffline(unittest.TestCase):
    def test_migration_guide_documents_phoneme_create_initial_code(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 3500]
        self.assertIn("ImportCatalog", tail)
        self.assertIn("AddCode", tail)
        self.assertIn("HermitCrab", tail)
        self.assertIn("Duplicate", tail)


if __name__ == "__main__":
    unittest.main()