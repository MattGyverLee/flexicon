"""
Offline ratchet for #1082: substantive CompareTo helper wired into merge and diff.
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
        self.assertIn("compareto_has_substantive_differences", text)

    def test_diff_uses_helper(self):
        text = DIFF.read_text(encoding="utf-8")
        self.assertIn("compareto_has_substantive_differences", text)


if __name__ == "__main__":
    unittest.main()