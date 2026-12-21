"""
Offline ratchet for #1120: API_ISSUES #941 documents HomographNumber NOT_COPIED semantics.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_HEADER = "## Issues #941 / #952:"


class TestIssue1120ApiIssuesHomographNotCopiedOffline(unittest.TestCase):
    def test_941_section_documents_homograph_not_copied_semantics(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.find(_HEADER)
        self.assertGreater(start, -1, _HEADER)
        end = text.find("\n## ", start + 1)
        section = text[start:end] if end != -1 else text[start:]
        self.assertIn("HomographNumber semantics", section)
        self.assertIn("NOT_COPIED", section)
        self.assertIn("#1037", section)
        self.assertIn("#1086", section)
        self.assertIn("#1096", section)


if __name__ == "__main__":
    unittest.main()