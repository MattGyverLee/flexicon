"""
Offline ratchet for #1553: FUNCTION_REFERENCE documents segment note write API (#1278).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
REFERENCE = REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"
SECTION_ANCHOR = "### SegmentOperations"


class TestIssue1553FunctionReferenceSegmentAddNoteOffline(unittest.TestCase):
    def test_segment_operations_catalog_documents_add_note(self):
        text = REFERENCE.read_text(encoding="utf-8")
        self.assertIn(SECTION_ANCHOR, text)
        idx = text.find(SECTION_ANCHOR)
        next_heading = text.find("\n### ", idx + 1)
        section = text[idx : next_heading if next_heading != -1 else None]
        self.assertIn("project.Segments.GetNotes(segment_or_hvo)", section)
        self.assertNotIn("no write helper in 4.14.0", section)
        self.assertIn("project.Segments.AddNote(segment_or_hvo, text, wsHandle=None, guid=None)", section)
        self.assertIn("project.Segments.CreateNote(segment_or_hvo, text, wsHandle=None, guid=None)", section)
        self.assertIn("#1278", section)


if __name__ == "__main__":
    unittest.main()