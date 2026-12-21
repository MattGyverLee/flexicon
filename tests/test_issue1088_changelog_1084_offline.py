"""
Offline ratchet for #1088: CHANGELOG documents #1084 merge update CompareTo gate.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"


class TestIssue1088Changelog1084Offline(unittest.TestCase):
    def test_unreleased_documents_1084_merge_gate(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        next_section = after_unreleased.partition("\n## [4.")[0]
        self.assertIn("#1084", next_section)
        self.assertIn("translation_guid_replacements", next_section)
        self.assertIn("MergeOperations.update_object", next_section)

    def test_1084_entry_follows_1082_in_fixed_section(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        unreleased, _, _ = text.partition("## [4.")
        idx_1082 = unreleased.find("#1082")
        idx_1084 = unreleased.find("#1084")
        self.assertGreater(idx_1082, 0, "missing #1082 unreleased entry")
        self.assertGreater(idx_1084, idx_1082, "#1084 entry should follow #1082")


if __name__ == "__main__":
    unittest.main()