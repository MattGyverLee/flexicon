"""Offline ratchet for #1206: #1007 CompareToDifferences migration section."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "`CompareTo()` returns `CompareToDifferences` (issue #1007, 4.14.0)"
)


class TestIssue1206Migration1007CompareToDifferencesOffline(unittest.TestCase):
    def test_migration_guide_documents_1007_compareto_differences(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("CompareToDifferences", tail)
        self.assertIn("guid_only_keys", tail)
        self.assertIn("__guid_only_keys__", tail)
        self.assertIn("#1007", tail)
        self.assertIn("#1082", tail)
        self.assertIn("#995", tail)
        self.assertIn(
            "test_issue1007_compareto_differences_contract.py", tail
        )


if __name__ == "__main__":
    unittest.main()