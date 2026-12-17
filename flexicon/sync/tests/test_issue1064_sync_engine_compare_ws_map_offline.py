"""Offline tests for SyncEngine ws_map on compare (#1064)."""

from types import SimpleNamespace
from unittest.mock import Mock, patch

import unittest

from flexicon.sync import SyncEngine


class TestSyncEngineCompareWsMap(unittest.TestCase):
    """#1064: compare and sync must thread ws_map into DiffEngine.compare."""

    WS_MAP = {"en-GB": "en"}

    def test_compare_forwards_ws_map_to_diff_engine(self):
        source, target = Mock(), Mock()
        engine = SyncEngine(source, target)
        diff_engine = engine.diff_engine
        captured = {}

        def _capture_compare(**kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                num_new=0,
                num_modified=0,
                num_deleted=0,
                num_conflicts=0,
            )

        with patch.object(
            engine, "_get_operations", return_value=Mock()
        ), patch.object(diff_engine, "compare", side_effect=_capture_compare):
            engine.compare("Allomorph", ws_map=self.WS_MAP)

        self.assertEqual(captured.get("ws_map"), self.WS_MAP)

    def test_sync_passes_ws_map_to_compare(self):
        source, target = Mock(writeEnabled=True), Mock(writeEnabled=True)
        engine = SyncEngine(source, target)
        compare_kwargs = {}

        def _capture_compare(**kwargs):
            compare_kwargs.update(kwargs)
            return SimpleNamespace(
                num_new=0,
                num_modified=0,
                num_deleted=0,
                new_changes=[],
                modified_changes=[],
            )

        with patch.object(engine, "compare", side_effect=_capture_compare):
            engine.sync("Allomorph", ws_map=self.WS_MAP)

        self.assertEqual(compare_kwargs.get("ws_map"), self.WS_MAP)


if __name__ == "__main__":
    unittest.main()