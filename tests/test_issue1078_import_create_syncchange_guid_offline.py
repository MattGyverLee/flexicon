"""
Offline ratchet for #1078: import create SyncChange.details carry translation remaps.
"""

from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
SELECTIVE = REPO_ROOT / "flexicon" / "sync" / "selective_import.py"
HIERARCHICAL = REPO_ROOT / "flexicon" / "sync" / "hierarchical_importer.py"
MERGE_OPS = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"


class TestIssue1078ImportCreateSyncChangeGuidOffline(unittest.TestCase):
    def test_merger_exposes_details_helper(self):
        text = MERGE_OPS.read_text(encoding="utf-8")
        self.assertIn("def details_for_last_translation_guid_replacements", text)

    def test_selective_import_create_calls_details_helper(self):
        text = SELECTIVE.read_text(encoding="utf-8")
        self.assertGreaterEqual(text.count("details_for_last_translation_guid_replacements()"), 2)
        self.assertIn("details=self.merger.details_for_last_translation_guid_replacements()", text)

    def test_hierarchical_importer_create_calls_details_helper(self):
        text = HIERARCHICAL.read_text(encoding="utf-8")
        self.assertGreaterEqual(text.count("details_for_last_translation_guid_replacements()"), 2)


if __name__ == "__main__":
    unittest.main()