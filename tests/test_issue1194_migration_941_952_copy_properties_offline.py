"""
Offline ratchet for #1194: MIGRATION_GUIDE documents 4.14.0
MergeOperations.copy_properties full sync surface (#941, #952).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "sync merge copies the full syncable payload (issues #941, #952, 4.14.0)"
)


class TestIssue1194Migration941952CopyPropertiesOffline(unittest.TestCase):
    def test_migration_guide_documents_941_952_copy_properties(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 6000]
        self.assertIn("ApplySyncableProperties", tail)
        self.assertIn("MorphTypeRA", tail)
        self.assertIn("HomographNumber", tail)
        self.assertIn("test_importer_962_953_954.py", tail)
        self.assertIn("ws_map", tail)
        self.assertIn("#952", tail)


if __name__ == "__main__":
    unittest.main()