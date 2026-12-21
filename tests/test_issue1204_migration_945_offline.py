"""
Offline ratchet for #1204: MIGRATION_GUIDE documents 4.14.0 lexeme-form delete
promotion (#945).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "promotes the first alternate (#945, 4.14.0)"


class TestIssue1204Migration945Offline(unittest.TestCase):
    def test_migration_guide_documents_945_lexeme_delete(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("AlternateFormsOS", tail)
        self.assertIn("LexemeFormOA", tail)
        self.assertIn("LcmObjectDeletedException", tail)
        self.assertIn("test_allomorph_delete_lexeme_form_live.py", tail)
        self.assertIn("test_allomorph_delete_lexeme_form_offline.py", tail)


if __name__ == "__main__":
    unittest.main()