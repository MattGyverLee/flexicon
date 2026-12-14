"""
Unit tests for MergeOperations.copy_properties writing-system handling.

Regression tests for issue #891: ``copy_properties`` received multistring
properties from ``GetSyncableProperties`` as ``{ws_id: text}`` dicts and
called the setter once per alternative WITHOUT the writing system, so every
alternative landed in the target's default writing system, each overwriting
the last.

These tests use small hand-written fakes rather than ``Mock`` because
``Mock`` answers ``hasattr`` for every name and accepts any call signature,
which is exactly what hid the bug.

Platform: offline (no FieldWorks / LCM required).
Copyright: Flexicon contributors.
"""

import logging
import unittest
from types import SimpleNamespace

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


class _FakeSenseOps:
    """Target-side ops shaped like LexSenseOperations (wsHandle=None).

    Stores one value per writing-system handle. A call without a handle
    writes to the default handle -- the behaviour the bug relied on.
    """

    def __init__(self, project, initial=None):
        self.project = project
        self.store = dict(initial or {})
        self.set_calls = []

    def GetGloss(self, sense_or_hvo, wsHandle=None):
        return self.store.get(wsHandle or DEFAULT_HANDLE, "")

    def SetGloss(self, sense_or_hvo, text, wsHandle=None):
        handle = wsHandle or DEFAULT_HANDLE
        self.set_calls.append((text, handle))
        self.store[handle] = text


class _FakeEtymologyOps:
    """Target-side ops shaped like EtymologyOperations, whose WS parameter
    is named ``ws`` rather than ``wsHandle``."""

    def __init__(self, project):
        self.project = project
        self.store = {}

    def GetGloss(self, etymology_or_hvo, ws=None):
        return self.store.get(ws or DEFAULT_HANDLE, "")

    def SetGloss(self, etymology_or_hvo, text, ws=None):
        self.store[ws or DEFAULT_HANDLE] = text


class _FakeNoWsOps:
    """Target-side ops whose setter cannot take a writing system at all."""

    def __init__(self, project):
        self.project = project
        self.store = {}

    def GetName(self, obj):
        return self.store.get(DEFAULT_HANDLE, "")

    def SetName(self, obj, name):
        self.store[DEFAULT_HANDLE] = name


def _target_obj():
    return SimpleNamespace(Hvo=4242, Guid="00000000-0000-0000-0000-000000000891")


class TestCopyPropertiesWritingSystems(unittest.TestCase):
    """Issue #891: each alternative must land in its own writing system."""

    def setUp(self):
        self.project = _fake_project({"en": EN_HANDLE, "fr": FR_HANDLE})
        self.merger = MergeOperations(self.project)

    def _copy(self, props, target_ops):
        return self.merger.copy_properties(
            source_obj=object(),
            target_obj=_target_obj(),
            source_ops=_FakeSourceOps(props),
            target_ops=target_ops,
        )

    def test_two_alternatives_land_in_their_own_writing_systems(self):
        target_ops = _FakeSenseOps(self.project)

        changed = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target_ops)

        self.assertTrue(changed)
        self.assertEqual(target_ops.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})
        self.assertCountEqual(target_ops.set_calls, [("house", EN_HANDLE), ("maison", FR_HANDLE)])

    def test_default_writing_system_not_overwritten_by_other_alternative(self):
        # Order matters for the original bug: the last alternative won. Try
        # both orders so the default-WS alternative is first and last.
        for props in ({"en": "house", "fr": "maison"}, {"fr": "maison", "en": "house"}):
            with self.subTest(order=list(props)):
                target_ops = _FakeSenseOps(self.project)
                self._copy({"Gloss": props}, target_ops)
                self.assertEqual(target_ops.store[DEFAULT_HANDLE], "house")
                self.assertNotIn(("maison", DEFAULT_HANDLE), target_ops.set_calls)

    def test_missing_target_writing_system_is_skipped_with_warning(self):
        target_ops = _FakeSenseOps(self.project)

        with self.assertLogs("flexicon", level="WARNING") as logs:
            changed = self._copy({"Gloss": {"en": "house", "de": "Haus"}}, target_ops)

        self.assertTrue(changed)
        # The German text is dropped, not written into the default WS.
        self.assertEqual(target_ops.store, {EN_HANDLE: "house"})
        self.assertNotIn("Haus", [text for text, _ in target_ops.set_calls])
        self.assertTrue(any("'de'" in line and "Gloss" in line for line in logs.output), logs.output)

    def test_only_missing_writing_systems_reports_no_change(self):
        target_ops = _FakeSenseOps(self.project, initial={EN_HANDLE: "keep me"})

        with self.assertLogs("flexicon", level="WARNING"):
            changed = self._copy({"Gloss": {"de": "Haus"}}, target_ops)

        self.assertFalse(changed)
        self.assertEqual(target_ops.store, {EN_HANDLE: "keep me"})
        self.assertEqual(target_ops.set_calls, [])

    def test_identical_alternatives_are_not_rewritten(self):
        target_ops = _FakeSenseOps(self.project, initial={EN_HANDLE: "house", FR_HANDLE: "maison"})

        changed = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target_ops)

        self.assertFalse(changed)
        self.assertEqual(target_ops.set_calls, [])

    def test_only_differing_alternative_is_written(self):
        target_ops = _FakeSenseOps(self.project, initial={EN_HANDLE: "house", FR_HANDLE: "old"})

        changed = self._copy({"Gloss": {"en": "house", "fr": "maison"}}, target_ops)

        self.assertTrue(changed)
        self.assertEqual(target_ops.set_calls, [("maison", FR_HANDLE)])

    def test_case_divergent_writing_system_id_resolves(self):
        # Same normalized-match policy as BaseOperations.ApplySyncableProperties.
        target_ops = _FakeSenseOps(self.project)

        self._copy({"Gloss": {"EN": "house", "fr": "maison"}}, target_ops)

        self.assertEqual(target_ops.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})

    def test_ambiguous_writing_system_id_raises(self):
        project = _fake_project({"en-US": 1, "en_us": 2})
        merger = MergeOperations(project)
        target_ops = _FakeSenseOps(project)

        with self.assertRaises(FP_ParameterError):
            merger.copy_properties(object(), _target_obj(), _FakeSourceOps({"Gloss": {"EN-us": "x"}}), target_ops)
        self.assertEqual(target_ops.set_calls, [])

    def test_setter_with_ws_parameter_named_ws(self):
        target_ops = _FakeEtymologyOps(self.project)

        self._copy({"Gloss": {"en": "far", "fr": "loin"}}, target_ops)

        self.assertEqual(target_ops.store, {EN_HANDLE: "far", FR_HANDLE: "loin"})

    def test_setter_without_ws_parameter_is_not_written_to_default(self):
        target_ops = _FakeNoWsOps(self.project)

        with self.assertLogs("flexicon", level="WARNING"):
            changed = self._copy({"Name": {"en": "noun", "fr": "nom"}}, target_ops)

        self.assertFalse(changed)
        self.assertEqual(target_ops.store, {})

    def test_writing_systems_resolved_against_target_ops_project(self):
        # The handle table comes from the project the target ops belong to,
        # not from MergeOperations.target_project (see #892, where that
        # attribute could hold the source project).
        wrong_project = _fake_project({"en": 100, "fr": 200})
        merger = MergeOperations(wrong_project)
        target_ops = _FakeSenseOps(self.project)

        merger.copy_properties(object(), _target_obj(), _FakeSourceOps({"Gloss": {"en": "house", "fr": "maison"}}), target_ops)

        self.assertEqual(target_ops.store, {EN_HANDLE: "house", FR_HANDLE: "maison"})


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
