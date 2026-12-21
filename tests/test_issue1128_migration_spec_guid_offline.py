"""Offline ratchet for #1128: MIGRATION_GUIDE documents C4 SpecGuid (#998/#1068)."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"
SECTION_MARKER = "## New: C4 grammar `SpecGuid` on feature-structure sync (4.14.0)"
REQUIRED = (
    "#1068",
    "#998",
    "#1026",
    "SpecGuid",
    "_ApplyFeatureStrucSpecMap",
    "GetSyncableProperties",
)


class TestIssue1128MigrationSpecGuidOffline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the 4.14.0 SpecGuid migration section."""

    def test_section_documents_c4_spec_guid_migration(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        tail = text[start + len(SECTION_MARKER) :]
        next_heading = tail.find("\n## ")
        section = text[start:] if next_heading < 0 else text[start : start + len(SECTION_MARKER) + next_heading]
        for phrase in REQUIRED:
            self.assertIn(phrase, section, msg=f"missing {phrase!r} in SpecGuid migration section")


if __name__ == "__main__":
    unittest.main()