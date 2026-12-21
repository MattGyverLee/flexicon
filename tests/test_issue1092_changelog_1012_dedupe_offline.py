"""
Offline ratchet for #1092: #1012 Added bullet has no duplicated merge paragraphs.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

# Substrings that appeared twice before #1092 (duplicate merge artifact).
_DUPLICATE_MARKERS = (
    "that engine's cumulative map (#1046)",
    "discards any stale ops remap at the start of ``update_object`` (#1047)",
)


class TestIssue1092Changelog1012DedupeOffline(unittest.TestCase):
    def test_unreleased_1012_added_bullet_is_coherent(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        unreleased, _, _ = after_unreleased.partition("\n## [4.")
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