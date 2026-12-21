"""
Offline ratchet for #1112: API_ISSUES #939 section documents HierarchicalImporter ws_map.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"

_STALE = "does not pass one yet"
_SECTION = "## Issues #941 / #952"


class TestIssue1112ApiIssues941WsMapOffline(unittest.TestCase):
    def test_939_section_documents_hierarchical_ws_map(self):
        text = DOC.read_text(encoding="utf-8")
        idx = text.find(_SECTION)
        self.assertGreater(idx, -1, f"missing {_SECTION!r}")
        section = text[idx : idx + 6000]
        self.assertNotIn(_STALE, section)
        self.assertIn("HierarchicalImporter.import_with_dependencies", section)
        self.assertIn("#1062", section)


if __name__ == "__main__":
    unittest.main()