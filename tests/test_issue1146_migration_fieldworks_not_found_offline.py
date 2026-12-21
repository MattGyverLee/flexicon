"""
Offline ratchet for #1146: MIGRATION_GUIDE documents 4.14.0
FP_FieldWorksNotFoundError.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "FP_FieldWorksNotFoundError` when FieldWorks is missing (4.14.0)"


class TestIssue1146MigrationFieldWorksNotFoundOffline(unittest.TestCase):
    def test_migration_guide_documents_fieldworks_not_found_error(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4000]
        self.assertIn("FP_ProjectError", tail)
        self.assertIn(".path", tail)
        self.assertIn("FLEXICON_FW_DIR", tail)


if __name__ == "__main__":
    unittest.main()