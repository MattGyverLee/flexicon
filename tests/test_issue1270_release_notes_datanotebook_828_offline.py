#
#   test_issue1270_release_notes_datanotebook_828_offline.py
#
#   Offline ratchet for #1270: RELEASE_NOTES_v4.13.1 documents DataNotebook #828
#   ICmMedia media linking (#1259), not pronunciation only.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
RELEASE_NOTES = REPO_ROOT / "RELEASE_NOTES_v4.13.1.md"


class TestIssue1270ReleaseNotesDataNotebook828Offline(unittest.TestCase):
    def setUp(self):
        self.text = RELEASE_NOTES.read_text(encoding="utf-8")

    def test_breaking_callout_mentions_datanotebook(self):
        start = self.text.find("`docs/MIGRATION_GUIDE.md`:")
        self.assertGreater(start, 0)
        block = self.text[start : start + 1200]
        self.assertIn("DataNotebookOperations", block)
        self.assertIn("#1259", block)
        self.assertIn("#828", block)

    def test_what_changed_documents_notebook_media(self):
        start = self.text.find("## What changed for you")
        self.assertGreater(start, 0)
        section = self.text[start:]
        self.assertIn("Notebook record media", section)
        self.assertIn("DataNotebookOperations", section)
        self.assertIn("ICmMedia", section)
        self.assertIn("#1259", section)
        pron_idx = section.find("Pronunciation media")
        nb_idx = section.find("Notebook record media")
        self.assertGreater(pron_idx, 0)
        self.assertGreater(nb_idx, pron_idx)


if __name__ == "__main__":
    unittest.main()