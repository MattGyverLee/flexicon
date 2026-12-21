"""
Offline ratchet for #1140: MIGRATION_GUIDE documents #1008 translation Guid recovery.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "Behaviour change: example translation create rows recover unusable Guids (issue #1008, 4.14.0)"
)


class TestIssue1140Migration1008Offline(unittest.TestCase):
    def test_migration_guide_documents_1008_translation_guid_recovery(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4500]
        self.assertIn("#1008", tail)
        self.assertIn("#985", tail)
        self.assertIn("GetLastTranslationGuidReplacements", tail)
        self.assertIn("translation_guid_replacements", tail)
        self.assertIn("ApplySyncableProperties", tail)


if __name__ == "__main__":
    unittest.main()