"""
Offline ratchet for #1202: MIGRATION_GUIDE documents 4.14.0 per-writing-system
merge copy (#891, #939, #928).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "sync merge keeps each writing-system alternative (#891, #939, #928, 4.14.0)"
)


class TestIssue1202Migration891WsOffline(unittest.TestCase):
    def test_migration_guide_documents_891_per_ws_copy(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 7000]
        self.assertIn("same Id", tail)
        self.assertIn("FP_ParameterError", tail)
        self.assertIn("#939", tail)
        self.assertIn("ws_map", tail)
        self.assertIn("test_merge_ops_writing_systems.py", tail)
        self.assertIn("needed_by_others", tail)


if __name__ == "__main__":
    unittest.main()