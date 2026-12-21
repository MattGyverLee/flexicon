"""
Offline ratchet for #1100: #941 NOT_COPIED changelog distinguishes Variant homograph.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"


class TestIssue1100Changelog941HomographOffline(unittest.TestCase):
    def test_unreleased_941_bullet_distinguishes_variant_homograph(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        unreleased, _, _ = after_unreleased.partition("\n## [4.")
        start = unreleased.find("**Sync copies every syncable field")
        self.assertNotEqual(start, -1)
        section = unreleased[start : start + 2500]
        self.assertIn("Not copied on LexEntry merge: `HomographNumber`", section)
        self.assertIn("#1037", section)
        self.assertIn("#1086", section)
        self.assertNotIn(
            "Not copied: `HomographNumber` (the target numbers its own",
            section,
        )


if __name__ == "__main__":
    unittest.main()