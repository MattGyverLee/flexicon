"""Offline ratchet for #1126: API_ISSUES #955 section documents C4 SpecGuid (#998/#1068)."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"
SECTION_MARKER = "## Issues #955 / #956 / #957:"
REQUIRED = (
    "#998",
    "#1068",
    "SpecGuid",
    "_ApplyFeatureStrucSpecMap",
)


class TestIssue1126ApiIssuesSpecGuidOffline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the #955 / #956 / #957 section."""

    def test_section_documents_c4_spec_guid_sync_wire(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        end = text.index("\n## ", start + 1)
        section = text[start:end]
        for phrase in REQUIRED:
            self.assertIn(phrase, section, msg=f"missing {phrase!r} in #955 / #956 / #957")


if __name__ == "__main__":
    unittest.main()