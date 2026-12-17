"""
Offline ratchet for #1051: HierarchicalImporter always feeds translation Guid
remaps into a SyncEngine (owned by default).
"""

from pathlib import Path
import re
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
IMPORTER = REPO_ROOT / "flexicon" / "sync" / "hierarchical_importer.py"


class TestIssue1051ImporterSyncEngineOffline(unittest.TestCase):
    def test_finalize_always_updates_sync_engine(self):
        text = IMPORTER.read_text(encoding="utf-8")
        self.assertIn("if run_replacements:", text)
        self.assertNotRegex(
            text,
            r"if run_replacements and self\.sync_engine is not None:",
            msg="remap feed must not be gated on an optional sync_engine (#1051)",
        )

    def test_constructor_creates_default_sync_engine(self):
        text = IMPORTER.read_text(encoding="utf-8")
        self.assertIn("_sync_engine_owned", text)
        self.assertIn("SyncEngine(source_project, target_project)", text)


if __name__ == "__main__":
    unittest.main()