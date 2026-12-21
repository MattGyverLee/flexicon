"""
Offline ratchet for #1154: MIGRATION_GUIDE documents 4.14.0
LCMObjectWrapper assignment write-through (#968).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "wrapper assignment writes through to the LCM (#968, 4.14.0)"


class TestIssue1154Migration968WrapperSetattrOffline(unittest.TestCase):
    def test_migration_guide_documents_wrapper_setattr_write_through(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("LCMObjectWrapper", tail)
        self.assertIn("AttributeError", tail)
        self.assertIn("lcm_object", tail)
        self.assertIn("shadow", tail.lower())


if __name__ == "__main__":
    unittest.main()