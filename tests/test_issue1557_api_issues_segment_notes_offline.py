"""
Offline ratchet for #1557: API_ISSUES Category 10 documents segment NotesOS
write API (#1278).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_SECTION = "## Category 10: SegmentOperations API changes (issues #172 / #174)"


class TestIssue1557ApiIssuesSegmentNotesOffline(unittest.TestCase):
    def test_category_10_documents_segment_notes_write_api(self):
        text = DOC.read_text(encoding="utf-8")
        idx = text.find(_SECTION)
        self.assertGreater(idx, -1, f"missing {_SECTION!r}")
        section = text[idx : idx + 12000]
        self.assertIn("Segment notes (`NotesOS`, issue #1278)", section)
        self.assertIn("AddNote", section)
        self.assertIn("CreateNote", section)
        self.assertIn("GetNotes", section)
        self.assertIn("ICmBaseAnnotation", section)
        self.assertIn("project.Notes", section)
        self.assertIn("#1278", section)


if __name__ == "__main__":
    unittest.main()