"""
Offline ratchet for #1549: MIGRATION_GUIDE documents GetFieldShape (#1369).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION = "## New: custom field shape metadata (`GetFieldShape`, issue #1369, 4.14.0)"


class TestIssue1549MigrationGuideGetFieldShapeOffline(unittest.TestCase):
    def test_migration_guide_documents_getfieldshape_migration(self):
        text = DOC.read_text(encoding="utf-8")
        self.assertIn(_SECTION, text)
        idx = text.find(_SECTION)
        section = text[idx : idx + 5000]
        self.assertIn("GetFieldShape", section)
        self.assertIn("GetAllFields", section)
        self.assertIn("destinationClassId", section)
        self.assertIn("listRootClassId", section)
        self.assertIn("GetDstClsId", section)


if __name__ == "__main__":
    unittest.main()