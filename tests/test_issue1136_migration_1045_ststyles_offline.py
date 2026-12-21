"""
Offline ratchet for #1136: MIGRATION_GUIDE documents #1045 StStyles API.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "Added: paragraph style operations (`StStyles`, #1045, 4.14.0)"


class TestIssue1136Migration1045StStylesOffline(unittest.TestCase):
    def test_migration_guide_documents_1045_ststyles(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("#1045", tail)
        self.assertIn("StStyles", tail)
        self.assertIn("GetSyncableProperties", tail)
        self.assertIn("ApplySyncableProperties", tail)
        self.assertIn("CopyFromStyle", tail)
        self.assertIn("BasedOnGuid", tail)
        self.assertIn("IStStyleFactory", tail)


if __name__ == "__main__":
    unittest.main()