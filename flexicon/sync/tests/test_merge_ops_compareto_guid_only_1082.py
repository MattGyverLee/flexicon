"""Offline tests for MergeOperations.update_object CompareTo guid_only_keys (#1082)."""

import unittest
from unittest.mock import MagicMock, Mock, patch

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.merge_ops import MergeOperations


class TestMergeOpsCompareToGuidOnly1082(unittest.TestCase):
    def test_skips_copy_properties_when_only_guid_only_differences(self):
        rows_src = [{"Guid": "aaaa", "Translation": {"en": "t"}}]
        rows_tgt = [{"Guid": "bbbb", "Translation": {"en": "t"}}]

        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["TranslationsOC"] = (rows_src, rows_tgt)
                diff.guid_only_keys = ("TranslationsOC",)
                return True, diff

        merger = MergeOperations(Mock())
        target_ops = _Ops()
        source_ops = _Ops()

        with patch(
            "flexicon.sync.merge_ops.cast_to_concrete", side_effect=lambda o: o
        ), patch.object(merger, "copy_properties") as copy_mock:
            changed = merger.update_object(Mock(), Mock(), source_ops, target_ops)

        self.assertFalse(changed)
        copy_mock.assert_not_called()

    def test_copies_when_substantive_difference_remains(self):
        class _Ops:
            def CompareTo(self, item1, item2, ops1=None, ops2=None):
                diff = CompareToDifferences()
                diff["Gloss"] = ({"en": "a"}, {"en": "b"})
                return True, diff

        merger = MergeOperations(Mock())
        with patch(
            "flexicon.sync.merge_ops.cast_to_concrete", side_effect=lambda o: o
        ), patch.object(merger, "copy_properties", return_value=True) as copy_mock:
            changed = merger.update_object(Mock(), Mock(), _Ops(), _Ops())

        self.assertTrue(changed)
        copy_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()