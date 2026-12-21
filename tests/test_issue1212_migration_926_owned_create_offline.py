"""Offline ratchet for #1212: #926 / #932 owned-object creation migration."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "creates owned objects under their owner (#926 / #932, 4.14.0)"
)


class TestIssue1212Migration926OwnedCreateOffline(unittest.TestCase):
    def test_migration_guide_documents_926_932_owned_create(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 6000]
        self.assertIn("CREATE_STRATEGIES", tail)
        self.assertIn("parent_obj", tail)
        self.assertIn("LexemeFormOA", tail)
        self.assertIn("create_blank_sense", tail)
        self.assertIn("cast_to_concrete", tail)
        self.assertIn("#926", tail)
        self.assertIn("#932", tail)
        self.assertIn("FP_ParameterError", tail)


if __name__ == "__main__":
    unittest.main()