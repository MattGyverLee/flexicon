#
#   test_lexentry_resolve_object.py
#
#   Class: TestLexEntryResolveObject
#          Offline regression coverage for issue #269:
#          LexEntryOperations.__ResolveObject never cast its input, so
#          an ICmObject-typed entry from a polymorphic collection blew
#          up on `entry.HeadWord` (defect 1), and the HVO branch's
#          `isinstance(obj, ILexEntry)` guard rejected genuine entries
#          because FLExProject.Object() -> ServiceLocator.GetObject()
#          is declared to return ICmObject (defect 2).
#
#          LexEntryOperations now resolves through the shared
#          BaseOperations._Resolve (typed object resolution). These
#          tests swap the ClassName -> interface lookup for a recorder
#          so the cast is observable; the actual downcast is covered by
#          the live test in test_lexentry_resolve_object_live.py.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import os
import sys
from unittest.mock import Mock

import pytest

_test_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(os.path.dirname(_test_dir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from tests.operations import mock_flex_project  # noqa: F401


class _FakeLCMObject:
    """Minimal stand-in for an LCM object reached as ICmObject."""

    def __init__(self, class_name, hvo=1):
        self.ClassName = class_name
        self.Hvo = hvo


def _make_ops(project):
    from flexicon.code.Lexicon.LexEntryOperations import LexEntryOperations

    return LexEntryOperations(project)


def _resolve(ops, value):
    return ops._Resolve(value, "LexEntry")


class _Cast:
    """Records a cast: wraps the object it was given."""

    def __init__(self, obj):
        self.obj = obj
        self.ClassName = obj.ClassName


@pytest.fixture
def recorded_casts(monkeypatch):
    """Every class name maps to _Cast; returns the names looked up."""
    from flexicon.code.Shared import object_resolution

    names = []

    def lookup(class_name):
        names.append(class_name)
        return _Cast

    monkeypatch.setattr(object_resolution, "INTERFACES", lookup)
    return names


class TestLexEntryResolveObject:
    """Coverage for both input branches after #269."""

    def test_entry_object_is_cast_to_its_concrete_interface(
        self, mock_flex_project, recorded_casts
    ):
        """
        Defect 1: the object branch must not be an identity return.
        """
        ops = _make_ops(mock_flex_project)
        entry = _FakeLCMObject("LexEntry", hvo=102)

        result = _resolve(ops, entry)

        assert isinstance(result, _Cast)
        assert result.obj is entry
        assert "LexEntry" in recorded_casts

    def test_entry_hvo_is_accepted_and_cast(
        self, mock_flex_project, recorded_casts
    ):
        """
        Defect 2: an HVO that resolves to a LexEntry must be accepted,
        even though project.Object() hands back an ICmObject-typed view
        that fails isinstance(obj, ILexEntry).
        """
        entry = _FakeLCMObject("LexEntry", hvo=4242)
        mock_flex_project.Object = Mock(return_value=entry)
        ops = _make_ops(mock_flex_project)

        result = _resolve(ops, 4242)

        mock_flex_project.Object.assert_called_once_with(4242)
        assert isinstance(result, _Cast)
        assert result.obj is entry

    def test_sense_hvo_is_rejected(self, mock_flex_project):
        """
        The legitimate rejection survives: ComponentLexemesRS may hold
        an ILexSense, and a sense's HVO is not a lexical entry.
        """
        from flexicon.code.FLExProject import FP_ParameterError

        sense = _FakeLCMObject("LexSense", hvo=777)
        mock_flex_project.Object = Mock(return_value=sense)
        ops = _make_ops(mock_flex_project)

        with pytest.raises(FP_ParameterError) as excinfo:
            _resolve(ops, 777)

        assert "Expected a LexEntry; got a LexSense." in str(excinfo.value)

    def test_non_entry_hvo_of_another_class_is_rejected(
        self, mock_flex_project
    ):
        """A ClassName that is not a LexEntry is refused."""
        from flexicon.code.FLExProject import FP_ParameterError

        other = _FakeLCMObject("WfiWordform", hvo=888)
        mock_flex_project.Object = Mock(return_value=other)
        ops = _make_ops(mock_flex_project)

        with pytest.raises(FP_ParameterError):
            _resolve(ops, 888)

    def test_unknown_classname_object_is_rejected(self, mock_flex_project):
        """
        An object whose ClassName names no LCM class is not a LexEntry.
        (Before typed object resolution it passed through unchanged.)
        """
        from flexicon.code.FLExProject import FP_ParameterError

        ops = _make_ops(mock_flex_project)
        exotic = _FakeLCMObject("SomeClassNotInTheRegistry", hvo=9)

        with pytest.raises(FP_ParameterError):
            _resolve(ops, exotic)

    def test_object_without_classname_is_rejected(self, mock_flex_project):
        """An object with no ClassName is not an LCM object at all."""
        from flexicon.code.FLExProject import FP_ParameterError

        ops = _make_ops(mock_flex_project)

        class _NoClassName:
            Hvo = 5

        with pytest.raises(FP_ParameterError) as excinfo:
            _resolve(ops, _NoClassName())

        assert "which is not an LCM object" in str(excinfo.value)
