"""
Unit tests for MergeOperations.copy_properties writing-system handling.

Regression tests for issue #891: ``copy_properties`` received multistring
properties from ``GetSyncableProperties`` as ``{ws_id: text}`` dicts and
called the setter once per alternative WITHOUT the writing system, so every
alternative landed in the target's default writing system, each overwriting
the last.

Since #941 the copy goes through the target ops' ApplySyncableProperties.
The fake target ops below apply with the real
``BaseOperations._apply_props_loop`` (the loop body of the base
ApplySyncableProperties) on a fake multistring, so these tests exercise the
real writing-system resolution, not a stand-in.

These tests use small hand-written fakes rather than ``Mock`` because
``Mock`` answers ``hasattr`` for every name and accepts any call signature,
which is exactly what hid the bug.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import logging
import unittest
from types import SimpleNamespace

from flexicon.code.BaseOperations import _apply_props_loop
from flexicon.code.exceptions import FP_ParameterError
from flexicon.sync.merge_ops import MergeOperations


# Target-project handles deliberately differ from anything a source project
# would use: handles are per-project and must be resolved by writing-system
# Id on the target side.
EN_HANDLE = 7
FR_HANDLE = 9
DEFAULT_HANDLE = EN_HANDLE


def _fake_project(ws_ids_to_handles):
    """A target project exposing only WritingSystems.GetAll()."""
    wss = [SimpleNamespace(Id=ws_id, Handle=h) for ws_id, h in ws_ids_to_handles.items()]
    return SimpleNamespace(
        writeEnabled=True,
        WritingSystems=SimpleNamespace(GetAll=lambda: list(wss)),
    )


class _FakeSourceOps:
    """Source side: only GetSyncableProperties is consulted."""

    def __init__(self, props):
        self._props = props

    def GetSyncableProperties(self, item):
        return self._props


class _FakeTsStringUtils:
    @staticmethod
    def MakeString(text, handle):
        return SimpleNamespace(Text=text)


class _FakeMultiString:
    """IMultiString stand-in: one text per writing-system handle."""

    def __init__(self, initial=None):
        self.store = dict(initial or {})
        self.set_calls = []

    def get_String(self, handle):
        return SimpleNamespace(Text=self.store.get(handle))

    def set_String(self, handle, ts_string):
        self.set_calls.append((ts_string.Text, handle))
        self.store[handle] = ts_string.Text


class _FakeApplyOps:
    """Target ops whose ApplySyncableProperties is the real base loop."""

    def __init__(self, project):
        self.project = project
        self.apply_calls = []

    def _ws_by_id(self):
        return {ws.Id: ws.Handle for ws in self.project.WritingSystems.GetAll()}

    def GetSyncableProperties(self, item):
        by_handle = {h: ws_id for ws_id, h in self._ws_by_id().items()}
        return {"Gloss": {by_handle[h]: t for h, t in item.Gloss.store.items() if t}}

    def ApplySyncableProperties(self, item, props, ws_map=None, fill_gaps=False):
        self.apply_calls.append((dict(props), ws_map, fill_gaps))
        _apply_props_loop(item, props, self._ws_by_id(), fill_gaps, ws_map=ws_map, _ts_string_utils=_FakeTsStringUtils)


def _target_obj(initial=None):
    return SimpleNamespace(
        Hvo=4242, Guid="00000000-0000-0000-0000-000000000891", Gloss=_FakeMultiString(initial)
    )


class TestCopyPropertiesWritingSystems(unittest.TestCase):
    """Issue #891: each alternative must land in its own writing system."""

    def setUp(self):
        self.project = _fake_project({"en": EN_HANDLE, "fr": FR_HANDLE})
        self.merger = MergeOperations(self.project)

    def _copy(self, props, target_obj, target_ops=None, **kwargs):
        target_ops = target_ops or _FakeApplyOps(self.project)
        changed = self.merger.copy_properties(
            source_obj=object(),
            target_obj=target_obj,
            source_ops=_FakeSourceOps(props),
            target_ops=target_ops,
            **kwargs,
        )
        return changed, target_ops

    def test_two_alternatives_land_in_their_own_writing_systems(self):
        target = _target_obj()

        changed, _ = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target)

        self.assertTrue(changed)
        self.assertEqual(target.Gloss.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})

    def test_default_writing_system_not_overwritten_by_other_alternative(self):
        # Order matters for the original bug: the last alternative won. Try
        # both orders so the default-WS alternative is first and last.
        for props in ({"en": "house", "fr": "maison"}, {"fr": "maison", "en": "house"}):
            with self.subTest(order=list(props)):
                target = _target_obj()
                self._copy({"Gloss": props}, target)
                self.assertEqual(target.Gloss.store[DEFAULT_HANDLE], "house")
                self.assertNotIn(("maison", DEFAULT_HANDLE), target.Gloss.set_calls)

    def test_missing_target_writing_system_is_skipped_with_warning(self):
        target = _target_obj()

        with self.assertLogs("flexicon", level="WARNING") as logs:
            changed, _ = self._copy({"Gloss": {"en": "house", "de": "Haus"}}, target)

        self.assertTrue(changed)
        # The German text is dropped, not written into the default WS.
        self.assertEqual(target.Gloss.store, {EN_HANDLE: "house"})
        self.assertTrue(any("'de'" in line and "Gloss" in line for line in logs.output), logs.output)

    def test_only_missing_writing_systems_reports_no_change(self):
        target = _target_obj({EN_HANDLE: "keep me"})

        with self.assertLogs("flexicon", level="WARNING"):
            changed, _ = self._copy({"Gloss": {"de": "Haus"}}, target)

        self.assertFalse(changed)
        self.assertEqual(target.Gloss.store, {EN_HANDLE: "keep me"})
        self.assertEqual(target.Gloss.set_calls, [])

    def test_identical_alternatives_are_not_rewritten(self):
        target = _target_obj({EN_HANDLE: "house", FR_HANDLE: "maison"})

        changed, ops = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target)

        self.assertFalse(changed)
        self.assertEqual(ops.apply_calls, [])
        self.assertEqual(target.Gloss.set_calls, [])

    def test_differing_alternative_is_written(self):
        target = _target_obj({EN_HANDLE: "house", FR_HANDLE: "old"})

        changed, _ = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target)

        self.assertTrue(changed)
        self.assertEqual(target.Gloss.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})

    def test_case_divergent_writing_system_id_resolves(self):
        # Same normalized-match policy as BaseOperations.ApplySyncableProperties.
        target = _target_obj()

        self._copy({"Gloss": {"EN": "house", "fr": "maison"}}, target)

        self.assertEqual(target.Gloss.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})

    def test_ambiguous_writing_system_id_raises(self):
        project = _fake_project({"en-US": 1, "en_us": 2})
        merger = MergeOperations(project)
        target = _target_obj()

        with self.assertRaises(FP_ParameterError):
            merger.copy_properties(object(), target, _FakeSourceOps({"Gloss": {"EN-us": "x"}}), _FakeApplyOps(project))
        self.assertEqual(target.Gloss.set_calls, [])

    def test_ws_map_sends_alternative_to_mapped_writing_system(self):
        # #941: projects that use different Ids for the same writing system.
        target = _target_obj()

        changed, ops = self._copy({"Gloss": {"en-GB": "colour"}}, target, ws_map={"en-GB": "en"})

        self.assertTrue(changed)
        self.assertEqual(target.Gloss.store, {EN_HANDLE: "colour"})
        self.assertEqual(ops.apply_calls[0][1], {"en-GB": "en"})

    def test_ws_map_identical_after_mapping_is_not_rewritten(self):
        target = _target_obj({EN_HANDLE: "colour"})

        changed, ops = self._copy({"Gloss": {"en-GB": "colour"}}, target, ws_map={"en-GB": "en"})

        self.assertFalse(changed)
        self.assertEqual(ops.apply_calls, [])

    def test_writing_systems_resolved_against_target_ops_project(self):
        # The handle table comes from the project the target ops belong to,
        # not from MergeOperations.target_project (see #892, where that
        # attribute could hold the source project).
        wrong_project = _fake_project({"en": 100, "fr": 200})
        merger = MergeOperations(wrong_project)
        target = _target_obj()

        merger.copy_properties(
            object(), target, _FakeSourceOps({"Gloss": {"en": "house", "fr": "maison"}}), _FakeApplyOps(self.project)
        )

        self.assertEqual(target.Gloss.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})


class _CountingMerger(MergeOperations):
    """Counts copy_properties calls and makes each one raise."""

    def __init__(self, project, error):
        super().__init__(project)
        self.copy_calls = 0
        self._error = error

    def copy_properties(self, *args, **kwargs):
        self.copy_calls += 1
        raise self._error


class _DifferentOps:
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        return True, {"properties": {"Gloss": {}}}


class _CompareFailsOps:
    def CompareTo(self, item1, item2, ops1=None, ops2=None):
        raise NotImplementedError("no CompareTo")


class TestUpdateObjectCopyErrors(unittest.TestCase):
    """A copy_properties error must surface once, not be retried."""

    def test_copy_error_after_compare_is_raised_and_not_retried(self):
        for ops in (_DifferentOps(), _CompareFailsOps()):
            with self.subTest(ops=type(ops).__name__):
                merger = _CountingMerger(_fake_project({"en": EN_HANDLE}), FP_ParameterError("ambiguous ws"))

                with self.assertRaises(RuntimeError) as ctx:
                    merger.update_object(_target_obj(), object(), ops, ops)

                self.assertEqual(merger.copy_calls, 1)
                self.assertIsInstance(ctx.exception.__cause__, FP_ParameterError)


if __name__ == "__main__":
    logging.basicConfig()
    unittest.main()
