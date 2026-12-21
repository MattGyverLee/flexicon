"""
Offline ratchet for #1094: [Unreleased] documents #1076/#1084 and coherent #1012 Added.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

_DUPLICATE_MARKERS = (
    "that engine's cumulative map (#1046)",
    "discards any stale ops remap at the start of ``update_object`` (#1047)",
)


class TestIssue1094Changelog4140Offline(unittest.TestCase):
    def _unreleased_section(self) -> str:
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        section, _, _ = after_unreleased.partition("\n## [4.")
        return section

    def test_fixed_documents_1076_after_1074(self):
        unreleased = self._unreleased_section()
        idx_1074 = unreleased.find("#1074")
        idx_1076 = unreleased.find("#1076")
        self.assertGreater(idx_1074, 0)
        self.assertGreater(idx_1076, idx_1074)
        self.assertIn("MergeOperations.update_object", unreleased)

    def test_fixed_documents_1084_after_1082(self):
        unreleased = self._unreleased_section()
        idx_1082 = unreleased.find("#1082")
        idx_1084 = unreleased.find("#1084")
        self.assertGreater(idx_1082, 0)
        self.assertGreater(idx_1084, idx_1082)
        self.assertIn("translation_guid_replacements", unreleased)

    def test_1012_added_bullet_has_no_duplicate_merge_paragraphs(self):
        unreleased = self._unreleased_section()
        self.assertIn(
            "**Translation GUID remaps after ``ApplySyncableProperties`` (#1012).**",
            unreleased,
        )
        self.assertIn("SelectiveImport", unreleased)
        self.assertIn("#1060", unreleased)
        for marker in _DUPLICATE_MARKERS:
            self.assertEqual(
                unreleased.count(marker),
                1,
                f"expected exactly one occurrence of {marker!r}",
            )
        self.assertNotIn(
            "payload ``Guid`` to the identity LCM assigned. ``flexicon.sync`` merge",
            unreleased,
        )


if __name__ == "__main__":
    unittest.main()