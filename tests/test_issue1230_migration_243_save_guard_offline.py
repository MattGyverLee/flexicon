"""Offline ratchet for #1230: #243 SaveChanges guard migration section."""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MIGRATION = REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_SECTION_ANCHOR = (
    "`SaveChanges()` depth guard and `CloseProject()` persistence (issue #243, 4.14.0)"
)


class TestIssue1230Migration243SaveGuardOffline(unittest.TestCase):
    def test_migration_guide_documents_243_save_guard(self):
        text = MIGRATION.read_text(encoding="utf-8")
        self.assertIn(_SECTION_ANCHOR, text)
        idx = text.find(_SECTION_ANCHOR)
        tail = text[idx : idx + 5000]
        self.assertIn("FP_TransactionError", tail)
        self.assertIn("CurrentDepth", tail)
        self.assertIn("undoable=False", tail)
        self.assertIn("CloseProject()", tail)
        self.assertIn("HasOpenSessionTask()", tail)
        self.assertIn("TRANSACTION_GUIDE.md", tail)
        self.assertIn("#243", tail)
        self.assertIn("Transaction()", tail)


if __name__ == "__main__":
    unittest.main()