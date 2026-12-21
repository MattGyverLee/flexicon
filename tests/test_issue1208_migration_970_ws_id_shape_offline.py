"""Offline ratchet for #1208: #970 ws_id migration section."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "pronunciation and notebook `Title` use `{ws_id: text}` (#970, 4.14.0)"
)


class TestIssue1208Migration970WsIdShapeOffline(unittest.TestCase):
    def test_migration_guide_documents_970_ws_id_shape(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 4000]
        self.assertIn("PronunciationOperations", tail)
        self.assertIn("CVPattern", tail)
        self.assertIn("Tone", tail)
        self.assertIn("DataNotebookOperations", tail)
        self.assertIn("#970", tail)
        self.assertIn("#957", tail)
        self.assertIn("#1156", tail)
        self.assertIn("{ws_id: text}", tail)


if __name__ == "__main__":
    unittest.main()