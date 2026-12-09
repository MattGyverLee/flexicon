#
#   test_issue599_allomorph_getform_affix_offline.py
#
#   Offline regression lock for issue #599: resolving an allomorph
#   (_Resolve(x, "MoForm")) must cast on ClassName so affix allomorphs
#   are never cast to IMoStemAllomorph (and vice versa), and must unwrap
#   GetAll() wrappers before casting.
#
#   Copyright 2026
#

import pathlib
from unittest.mock import MagicMock

import pytest

from flexicon.code.Lexicon import AllomorphOperations as mod
from flexicon.code.FLExProject import FP_ParameterError
from flexicon.code.Shared.wrapper_base import LCMObjectWrapper
from tests.operations import record_casts

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
LIVE_GATE = REPO_ROOT / "tests" / "operations" / "test_issue599_allomorph_getform_affix_live.py"


class _FakeLcm:
    def __init__(self, class_name):
        self.ClassName = class_name


def _make_ops():
    project = MagicMock()
    ops = mod.AllomorphOperations(project)
    return ops, project


class TestIssue599ResolverDispatch:
    def test_affix_object_is_cast_to_affix_not_stem(self, monkeypatch):
        casts = record_casts(monkeypatch)
        ops, _ = _make_ops()
        obj = _FakeLcm("MoAffixAllomorph")
        assert ops._Resolve(obj, "MoForm") is obj
        assert casts == [("IMoAffixAllomorph", obj)]

    def test_stem_object_is_cast_to_stem_not_affix(self, monkeypatch):
        casts = record_casts(monkeypatch)
        ops, _ = _make_ops()
        obj = _FakeLcm("MoStemAllomorph")
        assert ops._Resolve(obj, "MoForm") is obj
        assert casts == [("IMoStemAllomorph", obj)]

    def test_affix_hvo_is_cast_to_affix(self, monkeypatch):
        casts = record_casts(monkeypatch)
        ops, project = _make_ops()
        obj = _FakeLcm("MoAffixAllomorph")
        project.Object.return_value = obj
        ops._Resolve(1234, "MoForm")
        project.Object.assert_called_once_with(1234)
        assert casts == [("IMoAffixAllomorph", obj)]

    def test_wrapper_is_unwrapped_before_cast(self, monkeypatch):
        casts = record_casts(monkeypatch)
        ops, _ = _make_ops()
        raw = _FakeLcm("MoAffixAllomorph")
        wrapper = LCMObjectWrapper(raw)
        casts.clear()  # the wrapper casts its own object on construction
        ops._Resolve(wrapper, "MoForm")
        assert casts == [("IMoAffixAllomorph", raw)]

    def test_object_of_another_class_is_rejected(self):
        # Before typed object resolution a non-allomorph passed through
        # unchanged; now it is refused with a typed error.
        ops, _ = _make_ops()
        with pytest.raises(FP_ParameterError, match="Expected a MoForm; got a LexSense."):
            ops._Resolve(_FakeLcm("LexSense"), "MoForm")


def test_issue599_live_gate_module_exists():
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "MoAffixAllomorph" in text and "GetForm" in text
    assert "requires_live_project" in text
