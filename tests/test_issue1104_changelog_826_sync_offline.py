"""
Offline ratchet for #1104: #826 sync slice (#872–#882) appears under [Unreleased].
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

_HEADING = "**#826 sync field surface (#872–#882).**"


class TestIssue1104Changelog826SyncOffline(unittest.TestCase):
    def test_unreleased_826_sync_slice_documented(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        unreleased, _, _ = after_unreleased.partition("\n## [4.")
        self.assertIn(_HEADING, unreleased)
        self.assertIn("GetSyncableProperties", unreleased)
        self.assertIn("#872", unreleased)
        self.assertIn("#882", unreleased)
        self.assertIn("StrucChange", unreleased)
        self.assertIn("LexEntryType", unreleased)
        self.assertEqual(unreleased.count(_HEADING), 1)


if __name__ == "__main__":
    unittest.main()