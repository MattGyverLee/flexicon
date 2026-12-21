"""Offline ratchet for #1265: MIGRATION_GUIDE #828 documents DataNotebook ICmMedia."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"
SECTION_MARKER = "## Breaking Change: Pronunciation media is `ICmMedia`, not `ICmFile` (issue #828)"
REQUIRED = (
    "### Notebook records (`IRnGenericRec`, DataNotebook)",
    "project.DataNotebook.GetMediaFiles",
    "ICmMedia",
    "MediaFileRA",
    "#1259",
    "Category 8",
)


class TestIssue1265MigrationDatanotebook828Offline(unittest.TestCase):
    """Cloud-safe ratchet scoped to the #828 migration section."""

    def test_section_documents_datanotebook_mediafilesos_icmmedia(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        end = text.index("\n## ", start + 1)
        section = text[start:end]
        for phrase in REQUIRED:
            self.assertIn(phrase, section, msg=f"missing {phrase!r} in #828 section")


if __name__ == "__main__":
    unittest.main()