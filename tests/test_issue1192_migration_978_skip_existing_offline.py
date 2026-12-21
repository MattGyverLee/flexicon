"""
Offline ratchet for #1192: MIGRATION_GUIDE documents 4.14.0
HierarchicalImporter skip_existing=False owned-child idempotency (#978).
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "skip_existing=False` re-import must not duplicate owned children (issue #978, 4.14.0)"
)


class TestIssue1192Migration978SkipExistingOffline(unittest.TestCase):
    def test_migration_guide_documents_978_skip_existing_idempotency(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5000]
        self.assertIn("DependencyConfig", tail)
        self.assertIn("skip_existing=False", tail)
        self.assertIn("Allomorphs", tail)
        self.assertIn("test_importer_978.py", tail)
        self.assertIn("#973", tail)


if __name__ == "__main__":
    unittest.main()