"""Offline tests for FieldMatchStrategy ws_map via SyncEngine.compare (#1066)."""

from types import SimpleNamespace
from unittest.mock import Mock, patch

import unittest

from flexicon.sync import SyncEngine
from flexicon.sync.diff import ChangeType
from flexicon.sync.match_strategies import FieldMatchStrategy


def _project(ws_ids_to_handles):
    wss = [SimpleNamespace(Id=ws_id, Handle=h) for ws_id, h in ws_ids_to_handles.items()]
    return SimpleNamespace(WritingSystems=SimpleNamespace(GetAll=lambda: list(wss)))


class _Obj:
    def __init__(self, form_by_handle, guid_suffix="01"):
        self.Guid = f"00000000-0000-0000-0000-0000000000{guid_suffix}"
        self.ClassName = "MoStemAllomorph"
        self._form = dict(form_by_handle)

    def get_form(self, handle):
        return self._form.get(handle, "")


class _FormOps:
    def __init__(self, project, default_handle):
        self.project = project
        self.default = default_handle

    def GetForm(self, obj, wsHandle=None):
        return obj.get_form(wsHandle or self.default)

    def GetAll(self):
        return []


class TestSyncEngineFieldMatchWsMap1066(unittest.TestCase):
    """#1066: compare-level ws_map must reach FieldMatchStrategy matching."""

    WS_MAP = {"en-GB": "en"}

    def test_field_match_unchanged_with_compare_ws_map_only(self):
        text = "colour"
        source = _Obj({2: text}, "01")
        target = _Obj({7: text}, "02")
        source_ops = _FormOps(_project({"en-GB": 2}), 2)
        target_ops = _FormOps(_project({"en": 7}), 7)
        source_ops.GetAll = lambda: [source]
        target_ops.GetAll = lambda: [target]

        source_project = SimpleNamespace(Allomorphs=source_ops)
        target_project = SimpleNamespace(Allomorphs=target_ops)

        engine = SyncEngine(source_project, target_project)
        strategy = FieldMatchStrategy(key_fields=["form"])

        with patch.object(engine, "_get_operations", side_effect=[source_ops, target_ops]):
            result = engine.compare(
                "Allomorph",
                match_strategy=strategy,
                ws_map=self.WS_MAP,
            )

        self.assertEqual(result.num_new, 0)
        self.assertEqual(result.num_modified, 0)
        self.assertEqual(result.num_unchanged, 1)
        self.assertEqual(result.changes[0].change_type, ChangeType.UNCHANGED)

    def test_does_not_mutate_registered_strategy_ws_map(self):
        source, target = Mock(), Mock()
        engine = SyncEngine(source, target)
        strategy = FieldMatchStrategy(key_fields=["form"])
        original_id = id(strategy.ws_map)

        engine._strategy_with_ws_map(strategy, self.WS_MAP)

        self.assertIsNone(strategy.ws_map)
        self.assertEqual(id(strategy.ws_map), original_id)


if __name__ == "__main__":
    unittest.main()