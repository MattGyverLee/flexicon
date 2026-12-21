"""
Offline ratchet for #1110: #941 ws_map note documents HierarchicalImporter (#1062).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

_STALE = "does not take one yet"
_WS_MAP_ANCHOR = "New `ws_map` keyword"


class TestIssue1110Changelog941WsMapOffline(unittest.TestCase):
    def test_unreleased_941_ws_map_hierarchical_importer_documented(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        unreleased, _, _ = after_unreleased.partition("\n## [4.")
        self.assertNotIn(_STALE, unreleased)
        idx = unreleased.find(_WS_MAP_ANCHOR)
        self.assertGreater(idx, -1, f"missing {_WS_MAP_ANCHOR!r} under [Unreleased]")
        ws_section = unreleased[idx : idx + 800]
        self.assertIn("HierarchicalImporter", ws_section)
        self.assertIn("#1062", ws_section)
        self.assertIn("import_with_dependencies", ws_section)


if __name__ == "__main__":
    unittest.main()