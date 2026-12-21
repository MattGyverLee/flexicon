"""
Offline ratchet for #1106: #998 and #1048 bullets appear under [Unreleased].
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

_HEADING_998 = "**C4 feature-spec apply preserves ``SpecGuid`` (#998).**"
_HEADING_1048 = "**Shared translation-row compare (#1048).**"


class TestIssue1106Changelog9981048Offline(unittest.TestCase):
    def test_unreleased_998_and_1048_documented(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        self.assertIn("## [Unreleased]", text)
        _, _, after_unreleased = text.partition("## [Unreleased]")
        unreleased, _, _ = after_unreleased.partition("\n## [4.")
        self.assertIn(_HEADING_998, unreleased)
        self.assertIn(_HEADING_1048, unreleased)
        self.assertIn("_ApplyFeatureStrucSpecMap", unreleased)
        self.assertIn("translation_rows_equal_modulo_guid", unreleased)
        self.assertIn("#1025", unreleased)
        self.assertEqual(unreleased.count(_HEADING_998), 1)
        self.assertEqual(unreleased.count(_HEADING_1048), 1)


if __name__ == "__main__":
    unittest.main()