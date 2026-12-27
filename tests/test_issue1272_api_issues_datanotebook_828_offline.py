"""Offline ratchet for #1272: Category 8 documents DataNotebook #828 ICmMedia."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC = REPO_ROOT / "docs" / "API_ISSUES_CATEGORIZED.md"
SECTION_MARKER = "### Wrong element type / missing backreference (issues #828, #829, #830, #831, #832)"
ROW_TRAP = "| `MediaFilesOS` holds `ICmFile` |"
REQUIRED = (
    "DataNotebookOperations",
    "IRnGenericRec",
    "#1259",
)


class TestIssue1272ApiIssuesDataNotebook828Offline(unittest.TestCase):
    """Cloud-safe ratchet scoped to Category 8 MediaFilesOS row."""

    def test_mediafilesos_row_documents_datanotebook_icmmedia(self):
        text = DOC.read_text(encoding="utf-8")
        start = text.index(SECTION_MARKER)
        end = text.index("\n### ", start + 1)
        section = text[start:end]
        row_start = section.index(ROW_TRAP)
        row_end = section.index("\n", row_start)
        row = section[row_start:row_end]
        for phrase in REQUIRED:
            self.assertIn(phrase, row, msg=f"missing {phrase!r} in MediaFilesOS row")


if __name__ == "__main__":
    unittest.main()