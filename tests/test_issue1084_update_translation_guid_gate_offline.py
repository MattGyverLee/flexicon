"""
Offline ratchet for #1084: translation_guid_replacements on merge apply CompareTo gate.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MERGE_OPS = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"
ENGINE = REPO_ROOT / "flexicon" / "sync" / "engine.py"


class TestIssue1084UpdateTranslationGuidGateOffline(unittest.TestCase):
    def test_merge_ops_update_object_accepts_replacement_map(self):
        text = MERGE_OPS.read_text(encoding="utf-8")
        self.assertIn("translation_guid_replacements: Optional[Dict[str, str]] = None", text)
        self.assertIn("remap_translation_guid_rows", text)
        self.assertIn("translation_guid_replacements; skipping copy_properties", text)

    def test_sync_engine_forwards_map_to_update_object(self):
        text = ENGINE.read_text(encoding="utf-8")
        self.assertIn("translation_guid_replacements=translation_guid_replacements", text)

    def test_sync_resolves_cumulative_map_before_apply(self):
        text = ENGINE.read_text(encoding="utf-8")
        self.assertIn("translation_guid_replacements = self.translation_guid_replacements", text)


if __name__ == "__main__":
    unittest.main()