"""
Offline ratchet for #1148: MIGRATION_GUIDE documents 4.14.0
ExampleOperations.CompareTo guid_only_keys (#995).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "ExampleOperations.CompareTo` flags translation Guid-only drift (#995, 4.14.0)"
)


class TestIssue1148Migration995CompareToOffline(unittest.TestCase):
    def test_migration_guide_documents_compareto_guid_only_keys(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("guid_only_keys", tail)
        self.assertIn("TranslationsOC", tail)
        self.assertIn("translation_guid_replacements", tail)


if __name__ == "__main__":
    unittest.main()