"""
Offline ratchet for #1082: guid-only CompareTo drift must not trigger merge
or diff. The wiring helper is now compareto_has_merge_actionable_differences
(#1096/#1098), which extends the #1082 substantive check by also dropping
NOT_COPIED keys (except for VariantOperations); the original
compareto_has_substantive_differences remains public API.
"""

from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
COMPARE_TO = REPO_ROOT / "flexicon" / "code" / "Shared" / "compare_to.py"
MERGE_OPS = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"
DIFF = REPO_ROOT / "flexicon" / "sync" / "diff.py"


class TestIssue1082CompareToGuidOnlyOffline(unittest.TestCase):
    def test_helper_exists(self):
        text = COMPARE_TO.read_text(encoding="utf-8")
        self.assertIn("def compareto_has_substantive_differences", text)

    def test_merge_ops_uses_helper(self):
        text = MERGE_OPS.read_text(encoding="utf-8")
        self.assertIn("compareto_has_merge_actionable_differences", text)

    def test_diff_uses_helper(self):
        text = DIFF.read_text(encoding="utf-8")
        self.assertIn("compareto_has_merge_actionable_differences", text)


if __name__ == "__main__":
    unittest.main()