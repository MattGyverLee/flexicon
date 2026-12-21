"""Offline ratchet for #1210: #962 HierarchicalImporter validation migration."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "HierarchicalImporter` default validation accepts real entries (#962, 4.14.0)"
)


class TestIssue1210Migration962ImporterValidationOffline(unittest.TestCase):
    def test_migration_guide_documents_962_importer_validation(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5000]
        self.assertIn("importing_guids", tail)
        self.assertIn("validate_references", tail)
        self.assertIn("LinguisticValidator", tail)
        self.assertIn("MorphoSyntaxAnalysisRA", tail)
        self.assertIn("PartOfSpeechRA", tail)
        self.assertIn("#962", tail)
        self.assertIn("#953", tail)


if __name__ == "__main__":
    unittest.main()