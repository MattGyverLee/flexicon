"""
Offline ratchet for #1086: Variant HomographNumber on merge apply path.
"""

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
MERGE_OPS = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"


class TestIssue1086VariantHomographMergeOffline(unittest.TestCase):
    def test_merge_ops_variants_may_copy_homograph_number(self):
        text = MERGE_OPS.read_text(encoding="utf-8")
        self.assertIn("def _merge_skips_not_copied_key", text)
        self.assertIn('target_ops.__class__.__name__ == "VariantOperations"', text)
        self.assertIn("_merge_skips_not_copied_key(key, target_ops)", text)

    def test_apply_syncable_test_covers_variant_homograph(self):
        path = REPO_ROOT / "flexicon" / "sync" / "tests" / "test_merge_ops_apply_syncable.py"
        text = path.read_text(encoding="utf-8")
        self.assertIn("test_variant_homograph_number_reaches_apply_syncable", text)


if __name__ == "__main__":
    unittest.main()