"""
Offline ratchet for #1060: SelectiveImport surfaces translation Guid remaps.
"""

from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
SELECTIVE = REPO_ROOT / "flexicon" / "sync" / "selective_import.py"


class TestIssue1060SelectiveImportGuidOffline(unittest.TestCase):
    def test_finalize_feeds_sync_engine_without_optional_gate(self):
        text = SELECTIVE.read_text(encoding="utf-8")
        self.assertIn("_finalize_translation_guid_replacements", text)
        self.assertIn("if run_replacements:", text)
        self.assertNotIn("if run_replacements and self.sync_engine is not None:", text)

    def test_constructor_creates_default_sync_engine(self):
        text = SELECTIVE.read_text(encoding="utf-8")
        self.assertIn("_sync_engine_owned", text)
        self.assertIn("SyncEngine(source_project, target_project)", text)

    def test_both_import_methods_finalize(self):
        text = SELECTIVE.read_text(encoding="utf-8")
        self.assertGreaterEqual(text.count("_finalize_translation_guid_replacements(result)"), 2)


if __name__ == "__main__":
    unittest.main()