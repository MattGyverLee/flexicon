"""
Offline ratchet for #1090: CHANGELOG documents #1076 merge update CompareTo ws_map gate.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"


class TestIssue1090Changelog1076Offline(unittest.TestCase):
    def test_unreleased_documents_1076_merge_gate(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        next_section = after_unreleased.partition("\n## [4.")[0]
        self.assertIn("#1076", next_section)
        self.assertIn("MergeOperations.update_object", next_section)
        self.assertIn("ws_map", next_section)

    def test_1076_entry_follows_1074_in_fixed_section(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        unreleased, _, _ = text.partition("## [4.")
        idx_1074 = unreleased.find("#1074")
        idx_1076 = unreleased.find("#1076")
        self.assertGreater(idx_1074, 0, "missing #1074 unreleased entry")
        self.assertGreater(idx_1076, idx_1074, "#1076 entry should follow #1074")


if __name__ == "__main__":
    unittest.main()