"""
Offline ratchet for #1096: LexEntry HomographNumber CompareTo gate honours NOT_COPIED.
"""

import importlib.util
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
COMPARE_TO = REPO_ROOT / "flexicon" / "code" / "Shared" / "compare_to.py"
DIFF_PY = REPO_ROOT / "flexicon" / "sync" / "diff.py"
MERGE_OPS = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"


def _load_compare_to():
    spec = importlib.util.spec_from_file_location("_compare_to_1096", COMPARE_TO)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIssue1096LexEntryHomographCompareOffline(unittest.TestCase):
    def test_compare_to_exports_merge_actionable_helper(self):
        text = COMPARE_TO.read_text(encoding="utf-8")
        self.assertIn("def compareto_has_merge_actionable_differences", text)
        self.assertIn("MERGE_NOT_COPIED", text)
        self.assertIn("VariantOperations", text)

    def test_diff_engine_uses_merge_actionable_gate(self):
        text = DIFF_PY.read_text(encoding="utf-8")
        self.assertIn("compareto_has_merge_actionable_differences", text)
        self.assertNotIn(
            "compareto_has_substantive_differences(differences)",
            text,
        )

    def test_merge_update_uses_merge_actionable_gate(self):
        text = MERGE_OPS.read_text(encoding="utf-8")
        self.assertIn("compareto_has_merge_actionable_differences", text)
        self.assertIn("differences, target_ops", text)

    def test_merge_actionable_helper_lexentry_vs_variant(self):
        ct = _load_compare_to()

        class LexEntryOperations:
            pass

        class VariantOperations:
            pass

        homograph_only = ct.CompareToDifferences()
        homograph_only["HomographNumber"] = (0, 2)

        self.assertFalse(
            ct.compareto_has_merge_actionable_differences(
                homograph_only, LexEntryOperations()
            )
        )
        self.assertTrue(
            ct.compareto_has_merge_actionable_differences(
                homograph_only, VariantOperations()
            )
        )

    def test_merge_actionable_helper_gloss_plus_homograph_on_lexentry(self):
        ct = _load_compare_to()

        class LexEntryOperations:
            pass

        diff = ct.CompareToDifferences()
        diff["HomographNumber"] = (0, 2)
        diff["Gloss"] = ({"en": "a"}, {"en": "b"})
        self.assertTrue(
            ct.compareto_has_merge_actionable_differences(
                diff, LexEntryOperations()
            )
        )


if __name__ == "__main__":
    unittest.main()