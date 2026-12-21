"""Offline tests for LexEntry HomographNumber CompareTo merge gate (#1096)."""

import unittest
from unittest.mock import MagicMock, Mock, patch

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.merge_ops import MergeOperations


class TestMergeOpsLexEntryHomographCompare1096(unittest.TestCase):
    def test_lexentry_skips_copy_when_only_homograph_differs(self):
        class LexEntryOperations:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["HomographNumber"] = (1, 2)
                return True, diff

        merger = MergeOperations(Mock())
        target_ops = LexEntryOperations()
        source_ops = LexEntryOperations()

        with patch(
            "flexicon.sync.merge_ops.cast_to_concrete", side_effect=lambda o: o
        ), patch.object(merger, "copy_properties") as copy_mock:
            changed = merger.update_object(Mock(), Mock(), source_ops, target_ops)

        self.assertFalse(changed)
        copy_mock.assert_not_called()

    def test_variant_still_copies_when_only_homograph_differs(self):
        class VariantOperations:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["HomographNumber"] = (0, 1)
                return True, diff

        merger = MergeOperations(Mock())
        ops = VariantOperations()
        with patch(
            "flexicon.sync.merge_ops.cast_to_concrete", side_effect=lambda o: o
        ), patch.object(merger, "copy_properties", return_value=True) as copy_mock:
            changed = merger.update_object(Mock(), Mock(), ops, ops)

        self.assertTrue(changed)
        copy_mock.assert_called_once()

    def test_lexentry_copies_when_homograph_and_gloss_differ(self):
        class LexEntryOperations:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["HomographNumber"] = (1, 2)
                diff["Gloss"] = ({"en": "a"}, {"en": "b"})
                return True, diff

        merger = MergeOperations(Mock())
        ops = LexEntryOperations()
        with patch(
            "flexicon.sync.merge_ops.cast_to_concrete", side_effect=lambda o: o
        ), patch.object(merger, "copy_properties", return_value=True) as copy_mock:
            changed = merger.update_object(Mock(), Mock(), ops, ops)

        self.assertTrue(changed)
        copy_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()