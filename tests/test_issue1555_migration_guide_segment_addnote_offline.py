"""Offline ratchet for #1555: MIGRATION_GUIDE documents segment note write API (#1278)."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"
SECTION_MARKER = (
    "## New: segment note write API (`AddNote` / `CreateNote`, issue #1278, 4.14.0)"
)
REQUIRED = (
    "NotesOS",
    "ICmBaseAnnotation",
    "project.Segments.AddNote",
    "project.Segments.CreateNote",
    "guid=None",
    "GetNotes",
)


class TestIssue1555MigrationGuideSegmentAddnoteOffline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the #1278 migration section."""

    def test_section_documents_segment_add_note_migration(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        next_sec = text.find("\n## ", start + len(SECTION_MARKER))
        section = text[start : next_sec if next_sec != -1 else len(text)]
        for phrase in REQUIRED:
            self.assertIn(phrase, section, msg=f"missing {phrase!r} in #1278 section")


if __name__ == "__main__":
    unittest.main()