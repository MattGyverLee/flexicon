#
#   test_issue967_adhoc_prohibition_name_offline.py
#
#   Offline behaviour for MorphRuleOperations Get/SetName and Get/SetDescription
#   on ad hoc co-prohibition kinds (issue #967). Morpheme and allomorph
#   prohibitions have no Name/Description on the LCM type; grammatical
#   (MoAdhocProhibGr) does.
#
#   Copyright 2026
#

import contextlib
from unittest.mock import patch

import pytest

from flexicon.code.FLExProject import FP_ReadOnlyError
from flexicon.code.Grammar import MorphRuleOperations as morph_rule_module
from flexicon.code.Grammar.MorphRuleOperations import MorphRuleOperations


def _fake_its(value):
    holder = type("T", (), {})()
    holder.Text = value if isinstance(value, str) else str(value)
    return holder


class _Ms:
    def __init__(self, text=""):
        self._text = text
        self.writes = []

    def get_String(self, _ws):
        return self._text

    def set_String(self, _ws, text):
        self.writes.append(text)
        self._text = text


class _MorphProhib:
    ClassName = "MoMorphAdhocProhib"
    Disabled = False


class _AlloProhib:
    ClassName = "MoAlloAdhocProhib"
    Disabled = False


class _GrProhib:
    ClassName = "MoAdhocProhibGr"
    Disabled = False

    def __init__(self):
        self.Name = _Ms("gr-name")
        self.Description = _Ms("gr-desc")


def _ops(rule_obj, write_enabled=True):
    ops = MorphRuleOperations.__new__(MorphRuleOperations)
    ops.project = type("P", (), {"writeEnabled": write_enabled, "project": type("Pr", (), {"DefaultAnalWs": 1})()})()
    brackets = []

    @contextlib.contextmanager
    def _cm(label):
        brackets.append(label)
        yield

    ops._ValidateParam = lambda *a, **k: None
    def _ensure_write():
        if not write_enabled:
            raise FP_ReadOnlyError()

    ops._EnsureWriteEnabled = _ensure_write
    ops._TransactionCM = _cm
    ops._Resolve = lambda x, *_a, **_k: rule_obj if x is rule_obj else rule_obj
    ops._MorphRuleOperations__WSHandle = lambda _self, ws=None: ws or 1
    return ops, brackets


NO_NAME_KINDS = [
    ("MoMorphAdhocProhib", _MorphProhib),
    ("MoAlloAdhocProhib", _AlloProhib),
]


@pytest.mark.parametrize("class_name,factory", NO_NAME_KINDS)
class TestAdhocProhibitionWithoutNameFields:
    @patch.object(morph_rule_module, "ITsString", _fake_its)
    def test_get_name_returns_empty_string(self, class_name, factory):
        prohib = factory()
        ops, _ = _ops(prohib)
        assert ops.GetName(prohib) == ""

    @patch.object(morph_rule_module, "ITsString", _fake_its)
    def test_get_description_returns_empty_string(self, class_name, factory):
        prohib = factory()
        ops, _ = _ops(prohib)
        assert ops.GetDescription(prohib) == ""

    def test_set_name_is_no_op_without_transaction(self, class_name, factory):
        prohib = factory()
        ops, brackets = _ops(prohib)
        with patch.object(morph_rule_module, "TsStringUtils") as tsu:
            tsu.MakeString.return_value = "mk"
            ops.SetName(prohib, "ignored")
        assert brackets == []

    def test_set_description_is_no_op_without_transaction(self, class_name, factory):
        prohib = factory()
        ops, brackets = _ops(prohib)
        with patch.object(morph_rule_module, "TsStringUtils") as tsu:
            tsu.MakeString.return_value = "mk"
            ops.SetDescription(prohib, "ignored")
        assert brackets == []


class TestGrammaticalAdhocProhibitionNameFields:
    @patch.object(morph_rule_module, "ITsString", _fake_its)
    def test_get_name_and_description_read_lcm_fields(self):
        prohib = _GrProhib()
        ops, _ = _ops(prohib)
        assert ops.GetName(prohib) == "gr-name"
        assert ops.GetDescription(prohib) == "gr-desc"

    def test_set_name_updates_lcm_field_inside_transaction(self):
        prohib = _GrProhib()
        ops, brackets = _ops(prohib)
        with patch.object(morph_rule_module, "ITsString", _fake_its), patch.object(
            morph_rule_module, "TsStringUtils"
        ) as tsu:
            tsu.MakeString.return_value = "new-name"
            ops.SetName(prohib, "new-name")
        assert brackets == ["Set rule name 'new-name'"]
        assert prohib.Name.writes == ["new-name"]
        assert prohib.Name._text == "new-name"

    def test_set_description_updates_lcm_field_inside_transaction(self):
        prohib = _GrProhib()
        ops, brackets = _ops(prohib)
        with patch.object(morph_rule_module, "ITsString", _fake_its), patch.object(
            morph_rule_module, "TsStringUtils"
        ) as tsu:
            tsu.MakeString.return_value = "new-desc"
            ops.SetDescription(prohib, "new-desc")
        assert brackets == ["Set rule description"]
        assert prohib.Description.writes == ["new-desc"]
        assert prohib.Description._text == "new-desc"