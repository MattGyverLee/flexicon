"""Offline ratchet for #1196: #1071 per-create translation Guid remap bucket."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "each sync create gets its own translation Guid remap bucket (issue #1071, 4.14.0)"
)


class TestIssue1196Migration1071CreateRemapOffline(unittest.TestCase):
    def test_migration_guide_documents_1071_per_create_remap_bucket(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5500]
        self.assertIn("begin_per_object_translation_guid_capture", tail)
        self.assertIn("translation_guid_replacements", tail)
        self.assertIn("SyncChange", tail)
        self.assertIn("result.changes", tail)
        self.assertIn("#1078", tail)
        self.assertIn("#1047", tail)
        self.assertIn("#1050", tail)


if __name__ == "__main__":
    unittest.main()