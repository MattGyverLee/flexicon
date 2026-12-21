"""Offline ratchet for #1216: #892 HierarchicalImporter construction migration."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = "HierarchicalImporter` construction and lookup (#892, 4.14.0)"


class TestIssue1216Migration892HierarchicalImporterOffline(unittest.TestCase):
    def test_migration_guide_documents_892_hierarchical_importer_construction(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5500]
        self.assertIn("TypeError", tail)
        self.assertIn("MergeOperations(target_project)", tail)
        self.assertIn("Object(guid)", tail)
        self.assertIn("validate_references", tail)
        self.assertIn("#932", tail)


if __name__ == "__main__":
    unittest.main()