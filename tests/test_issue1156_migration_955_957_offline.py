"""
Offline ratchet for #1156: MIGRATION_GUIDE documents 4.14.0
ApplySyncableProperties payload changes (#955 / #956 / #957).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "sync payload shape for references, lexeme form, and single strings "
    "(#955 / #956 / #957, 4.14.0)"
)


class TestIssue1156Migration955957Offline(unittest.TestCase):
    def test_migration_guide_documents_apply_syncable_payload_shape(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5500]
        self.assertIn("MorphTypeRA", tail)
        self.assertIn("LexemeForm", tail)
        self.assertIn("{ws_id: text}", tail)
        self.assertIn("ws_map", tail)


if __name__ == "__main__":
    unittest.main()