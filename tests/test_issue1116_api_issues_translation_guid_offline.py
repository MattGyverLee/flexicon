"""
Offline ratchet for #1116: API_ISSUES #941 section documents translation Guid remaps.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_SECTION = "## Issues #941 / #952"


class TestIssue1116ApiIssuesTranslationGuidOffline(unittest.TestCase):
    def test_941_section_documents_translation_guid_and_sync_engine(self):
        text = DOC.read_text(encoding="utf-8")
        idx = text.find(_SECTION)
        self.assertGreater(idx, -1, f"missing {_SECTION!r}")
        section = text[idx : idx + 8000]
        self.assertIn("translation_guid_replacements", section)
        self.assertIn("sync_engine", section)
        self.assertIn("#1078", section)
        self.assertIn("#1051", section)


if __name__ == "__main__":
    unittest.main()