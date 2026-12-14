"""
Offline regression tests for issue #949: diff fallback and field matching
must compare multistring fields per writing system (and honour ws_map), not
via each project's default writing system.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import unittest
from types import SimpleNamespace

from flexicon.sync.diff import ChangeType, DiffEngine
from flexicon.sync.match_strategies import FieldMatchStrategy, GuidMatchStrategy

# Source project: default analysis "pt".
SRC = {"pt": 1, "en": 2, "seh": 3}
SRC_DEFAULT_ANAL = SRC["pt"]

# Target project: default analysis "en".
TGT = {"en": 7, "pt": 9, "seh": 11}
TGT_DEFAULT_ANAL = TGT["en"]


def _project(ws_ids_to_handles):
    wss = [SimpleNamespace(Id=ws_id, Handle=h) for ws_id, h in ws_ids_to_handles.items()]
    return SimpleNamespace(WritingSystems=SimpleNamespace(GetAll=lambda: list(wss)))


class _Obj:
    def __init__(self, form_by_handle):
        self.Guid = "00000000-0000-0000-0000-000000000099"
        self.ClassName = "MoStemAllomorph"
        self._form = dict(form_by_handle)

    def get_form(self, handle):
        return self._form.get(handle, "")


class _FormOps:
    """Allomorph-shaped: GetForm(obj, wsHandle=None) reads per handle."""

    def __init__(self, project, default_handle):
        self.project = project
        self.default = default_handle

    def GetForm(self, obj, wsHandle=None):
        return obj.get_form(wsHandle or self.default)

    def GetAll(self):
        return []


class TestDiffEngineWritingSystems949(unittest.TestCase):
    """DiffEngine._compare_objects fallback without CompareTo()."""

    def setUp(self):
        self.engine = DiffEngine()
        self.source_ops = _FormOps(_project(SRC), SRC_DEFAULT_ANAL)
        self.target_ops = _FormOps(_project(TGT), TGT_DEFAULT_ANAL)

    def test_same_form_every_ws_unchanged_when_defaults_differ(self):
        """Portuguese text in pt on both sides must not look modified."""
        form_text = "casa"
        source = _Obj({SRC["pt"]: form_text})
        target = _Obj({TGT["pt"]: form_text})

        is_modified, details = self.engine._compare_objects(
            source, target, self.source_ops, self.target_ops, None, None
        )

        self.assertFalse(is_modified, details)
        self.assertEqual(details, {})

    def test_ws_map_aligns_ids_before_compare(self):
        """en-GB on the source lines up with en on the target via ws_map."""
        text = "colour"
        source = _Obj({SRC["en"]: text})
        target = _Obj({TGT["en"]: text})
        source_ops = _FormOps(_project({"en-GB": 2}), 2)
        ws_map = {"en-GB": "en"}

        is_modified, _ = self.engine._compare_objects(
            source,
            target,
            source_ops,
            self.target_ops,
            None,
            None,
            ws_map=ws_map,
        )

        self.assertFalse(is_modified)

    def test_real_difference_in_shared_writing_system_is_modified(self):
        source = _Obj({SRC["pt"]: "um"})
        target = _Obj({TGT["pt"]: "dois"})

        is_modified, details = self.engine._compare_objects(
            source, target, self.source_ops, self.target_ops, None, None
        )

        self.assertTrue(is_modified)
        self.assertIn("Form", details)

    def test_compare_marks_unchanged_when_defaults_differ(self):
        form_text = "run"
        source = _Obj({SRC["seh"]: form_text})
        target = _Obj({TGT["seh"]: form_text})
        source_ops = _FormOps(_project(SRC), SRC["seh"])
        target_ops = _FormOps(_project(TGT), TGT["seh"])
        source_ops.GetAll = lambda: [source]
        target_ops.GetAll = lambda: [target]

        source.Guid = target.Guid = "00000000-0000-0000-0000-000000000001"

        result = self.engine.compare(
            source_ops,
            target_ops,
            SimpleNamespace(Allomorphs=source_ops),
            SimpleNamespace(Allomorphs=target_ops),
            GuidMatchStrategy(),
        )

        self.assertEqual(result.num_modified, 0)
        self.assertEqual(result.num_unchanged, 1)
        self.assertEqual(result.changes[0].change_type, ChangeType.UNCHANGED)


class TestFieldMatchStrategyWritingSystems949(unittest.TestCase):
    """FieldMatchStrategy must not compare default-WS strings across projects."""

    def setUp(self):
        self.source_project = SimpleNamespace()
        self.target_project = SimpleNamespace()

    def _ops_pair(self):
        source_ops = _FormOps(_project(SRC), SRC_DEFAULT_ANAL)
        target_ops = _FormOps(_project(TGT), TGT_DEFAULT_ANAL)
        self.source_project.Allomorphs = source_ops
        self.target_project.Allomorphs = target_ops
        return source_ops, target_ops

    def test_matches_when_vernacular_form_same_but_defaults_differ(self):
        text = "kukú"
        source = _Obj({SRC["seh"]: text, SRC["pt"]: "galinha"})
        target_match = _Obj({TGT["seh"]: text, TGT["en"]: "chicken"})
        target_other = _Obj({TGT["seh"]: "other", TGT["en"]: "x"})
        source.ClassName = target_match.ClassName = target_other.ClassName = "MoStemAllomorph"

        self._ops_pair()
        strategy = FieldMatchStrategy(key_fields=["form"])

        match = strategy.match(source, [target_other, target_match], self.source_project, self.target_project)

        self.assertIs(match, target_match)

    def test_ws_map_field_match(self):
        text = "colour"
        source = _Obj({2: text})
        target = _Obj({TGT["en"]: text})
        source_ops = _FormOps(_project({"en-GB": 2}), 2)
        target_ops = _FormOps(_project(TGT), TGT_DEFAULT_ANAL)
        self.source_project.Allomorphs = source_ops
        self.target_project.Allomorphs = target_ops

        strategy = FieldMatchStrategy(key_fields=["form"], ws_map={"en-GB": "en"})

        match = strategy.match(source, [target], self.source_project, self.target_project)

        self.assertIs(match, target)

    def test_same_text_in_different_writing_systems_do_not_match(self):
        """Default-WS-only comparison used to match unrelated writing systems."""
        text = "casa"
        source = _Obj({SRC["pt"]: text})
        target = _Obj({TGT["en"]: text})
        self._ops_pair()
        strategy = FieldMatchStrategy(key_fields=["form"])

        match = strategy.match(
            source,
            [target],
            self.source_project,
            self.target_project,
        )

        self.assertIsNone(match)


if __name__ == "__main__":
    unittest.main()
