"""
Offline ratchet for #1108: API_ISSUES must not claim #949 diff/match is unfixed.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_STALE = "still compare\ndefault-writing-system text across projects (#949)."


class TestIssue1108ApiIssues949StaleOffline(unittest.TestCase):
    def test_939_section_documents_949_fixed(self):
        text = DOC.read_text(encoding="utf-8")
        self.assertNotIn(_STALE, text)
        idx = text.find("## Issues #939 / #928")
        self.assertGreater(idx, -1)
        section = text[idx : idx + 5000]
        self.assertIn("**Read/compare path (#949).**", section)
        self.assertIn("#976", section)


if __name__ == "__main__":
    unittest.main()