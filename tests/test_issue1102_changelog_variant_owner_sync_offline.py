"""
Offline ratchet for #1102: CHANGELOG documents variant owner-entry sync (#884–#1041).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"


def _unreleased_section(text: str) -> str:
    assert "## [Unreleased]" in text
    _, _, after = text.partition("## [Unreleased]")
    return after.partition("\n## [4.")[0]


class TestIssue1102ChangelogVariantOwnerSyncOffline(unittest.TestCase):
    def test_unreleased_documents_variant_owner_entry_sync(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        section = _unreleased_section(text)
        self.assertIn("VariantOperations", section)
        self.assertIn("#1037", section)
        self.assertIn("HomographNumber", section)
        self.assertIn("#884", section)
        self.assertIn("#1041", section)

    def test_variant_entry_is_under_fixed_before_1074(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        unreleased, _, _ = text.partition("## [4.")
        idx_variant = unreleased.find("Variant reference owner-entry sync")
        idx_1074 = unreleased.find("#1074")
        self.assertGreater(idx_variant, 0, "missing variant owner-entry unreleased entry")
        self.assertGreater(idx_1074, idx_variant, "variant entry should precede #1074 bullet")


if __name__ == "__main__":
    unittest.main()