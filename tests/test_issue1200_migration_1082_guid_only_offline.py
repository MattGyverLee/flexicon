"""Offline ratchet for #1200: #1082 CompareTo guid_only_keys migration section."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "CompareTo `guid_only_keys` on sync gates (issue #1082, 4.14.0)"
)


class TestIssue1200Migration1082GuidOnlyOffline(unittest.TestCase):
    def test_migration_guide_documents_1082_guid_only_keys(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("guid_only_keys", tail)
        self.assertIn("compareto_has_substantive_differences", tail)
        self.assertIn("DiffEngine", tail)
        self.assertIn("MergeOperations.update_object", tail)
        self.assertIn("#1082", tail)
        self.assertIn("#1012", tail)
        self.assertIn("#1074", tail)
        self.assertIn("test_issue1082_compareto_guid_only_offline.py", tail)


if __name__ == "__main__":
    unittest.main()