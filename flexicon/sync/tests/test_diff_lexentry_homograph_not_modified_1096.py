"""DiffEngine must not report MODIFIED for LexEntry-only HomographNumber drift (#1096)."""

import unittest
from unittest.mock import Mock

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.diff import DiffEngine


class TestDiffLexEntryHomographNotModified1096(unittest.TestCase):
    def test_homograph_only_lexentry_compare_reports_unchanged(self):
        class LexEntryOperations:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["HomographNumber"] = (0, 2)
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            LexEntryOperations(),
            LexEntryOperations(),
            Mock(),
            Mock(),
        )
        self.assertFalse(modified)
        self.assertEqual(details, {})

    def test_variant_homograph_only_still_modified(self):
        class VariantOperations:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["HomographNumber"] = (0, 1)
                return True, diff

        engine = DiffEngine()
        modified, details = engine._compare_objects(
            Mock(),
            Mock(),
            VariantOperations(),
            VariantOperations(),
            Mock(),
            Mock(),
        )
        self.assertTrue(modified)
        self.assertIn("HomographNumber", details)


if __name__ == "__main__":
    unittest.main()