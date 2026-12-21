"""Offline ratchet for #1214: #933 / #934 / #927 importer policy migration."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "resolver maps and error policy (#933 / #934 / #927, 4.14.0)"
)


class TestIssue1214Migration933ImporterPolicyOffline(unittest.TestCase):
    def test_migration_guide_documents_933_934_927_importer_policy(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 7500]
        self.assertIn("MorphoSyntaxAnalysisRA", tail)
        self.assertIn("IMPORT_DATA_ERRORS", tail)
        self.assertIn("num_would_create", tail)
        self.assertIn("would_create()", tail)
        self.assertIn("import_related", tail)
        self.assertIn("allow_cycles", tail)
        self.assertIn("validate_all", tail)
        self.assertIn("#933", tail)
        self.assertIn("#934", tail)
        self.assertIn("#927", tail)
        self.assertIn("is_import_data_error", tail)


if __name__ == "__main__":
    unittest.main()