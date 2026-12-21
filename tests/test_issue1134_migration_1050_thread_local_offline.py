"""
Offline ratchet for #1134: MIGRATION_GUIDE documents #1050 thread-local
translation Guid remap reads.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "translation Guid remap reads are thread-local (#1050, 4.14.0)"


class TestIssue1134Migration1050ThreadLocalOffline(unittest.TestCase):
    def test_migration_guide_documents_1050_thread_local_reads(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4000]
        self.assertIn("#1050", tail)
        self.assertIn("GetLastTranslationGuidReplacements", tail)
        self.assertIn("TakeLastTranslationGuidReplacements", tail)
        self.assertIn("thread-local", tail)
        self.assertIn("translation_guid_replacements", tail)


if __name__ == "__main__":
    unittest.main()