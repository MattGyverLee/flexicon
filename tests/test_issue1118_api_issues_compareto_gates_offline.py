"""
Offline ratchet for #1118: API_ISSUES #941 documents update_object CompareTo gates.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_HEADER = "## Issues #941 / #952:"


class TestIssue1118ApiIssuesComparetoGatesOffline(unittest.TestCase):
    def test_941_section_documents_compareto_update_gates(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.find(_HEADER)
        self.assertGreater(start, -1, _HEADER)
        end = text.find("\n## ", start + 1)
        section = text[start:end] if end != -1 else text[start:]
        self.assertIn("CompareTo gate on update", section)
        self.assertIn("#1076", section)
        self.assertIn("#1084", section)
        self.assertIn("#1082", section)
        self.assertIn("translation_guid_replacements", section)
        self.assertIn("guid_only_keys", section)


if __name__ == "__main__":
    unittest.main()