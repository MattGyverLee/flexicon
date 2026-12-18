"""Offline tests for MergeOperations.update_object ws_map on CompareTo (#1076)."""

import unittest
from types import SimpleNamespace
from unittest import mock

from flexicon.code.Shared.compare_to import CompareToDifferences
from flexicon.sync.merge_ops import MergeOperations


class _Ops:
    def __init__(self, differences):
        self._differences = differences
        self.project = object()

    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        return True, self._differences

    def GetSyncableProperties(self, item):
        return {"Gloss": {"en": "colour"}}

    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        raise AssertionError("ApplySyncableProperties must not run when ws_map aligns values")


class TestMergeOpsUpdateCompareToWsMap1076(unittest.TestCase):
    """#1076: update_object must not copy when CompareTo only differs by ws Ids."""

    def test_update_skips_copy_when_ws_map_aligns_multistring(self):
        diff = CompareToDifferences()
        diff["Gloss"] = ({"en-GB": "colour"}, {"en": "colour"})
        ops = _Ops(diff)
        source = SimpleNamespace(Guid="00000000-0000-0000-0000-000000000001")
        target = SimpleNamespace(Guid="00000000-0000-0000-0000-000000000002")

        merger = MergeOperations()
        with mock.patch.object(merger, "copy_properties") as copy_mock:
            changed = merger.update_object(
                target_obj=target,
                source_obj=source,
                source_ops=ops,
                target_ops=ops,
                ws_map={"en-GB": "en"},
            )

        self.assertFalse(changed)
        copy_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()