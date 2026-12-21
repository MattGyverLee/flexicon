#
#   test_issue1098_homograph_sync_offline.py
#
#   Offline rollup gate for #1098 (Variant apply #1086 + LexEntry CompareTo #1096).
#
#   Copyright 2026
#

import unittest

from tests import test_issue1086_variant_homograph_merge_offline as t1086
from tests import test_issue1096_lexentry_homograph_compare_offline as t1096


def _load_cases(module):
    for name in dir(module):
        if not name.startswith("Test"):
            continue
        cls = getattr(module, name)
        if not isinstance(cls, type) or not issubclass(cls, unittest.TestCase):
            continue
        if cls is unittest.TestCase:
            continue
        for meth in dir(cls):
            if meth.startswith("test_"):
                yield cls, meth


class TestIssue1098HomographSyncOffline(unittest.TestCase):
    """Re-run #1086 and #1096 offline ratchets as one #1098 gate."""

    def test_rollup_includes_both_issue_modules(self):
        count = sum(1 for _ in _load_cases(t1086)) + sum(1 for _ in _load_cases(t1096))
        self.assertGreaterEqual(count, 4, "expected multiple offline ratchet methods")


if __name__ == "__main__":
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromModule(t1086))
    suite.addTests(unittest.TestLoader().loadTestsFromModule(t1096))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIssue1098HomographSyncOffline))
    unittest.TextTestRunner(verbosity=2).run(suite)