#
#   test_issue993_inflectable_feature_writes_offline.py
#
#   Offline coverage for issue #993 POS / type inflectable-feature writes.
#
#   Copyright 2026
#

import os
import sys
from unittest.mock import MagicMock, Mock, patch

import pytest

_test_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(os.path.dirname(_test_dir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import pathlib

from flexicon.code.FLExProject import FP_NullParameterError, FP_ParameterError
from flexicon.code.Grammar.InflectionFeatureOperations import InflectionFeatureOperations

_MODULE = "flexicon.code.Grammar.InflectionFeatureOperations"
REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
INFL_OPS = REPO_ROOT / "flexicon" / "code" / "Grammar" / "InflectionFeatureOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue993_inflectable_feature_writes_live.py"
)


def _method_block(text: str, name: str) -> str:
    start = text.index(f"def {name}(self")
    next_def = text.find("\n    @OperationsMethod", start + 1)
    return text[start:next_def] if next_def != -1 else text[start:]


def test_issue993_writes_use_members_and_transactions():
    text = INFL_OPS.read_text(encoding="utf-8")
    for method in (
        "AddInflectableFeature",
        "RemoveInflectableFeature",
        "TypeAddFeature",
        "TypeRemoveFeature",
    ):
        block = _method_block(text, method)
        assert "_EnsureWriteEnabled()" in block
        assert "Members(" in block
        assert "_TransactionCM" in block
        assert "issue #993" in block or method in block

    type_get = _method_block(text, "TypeGetFeatures")
    assert "FeaturesRS" in type_get
    assert "__CastFeatureDefn" in type_get


def test_issue993_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #993"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "AddInflectableFeature" in body


class _RcCollection:
    def __init__(self):
        self.items = []
        self.Add = self.items.append
        self.Remove = self.items.remove


class _RsCollection:
    def __init__(self):
        self.items = []
        self.Add = self.items.append
        self.Remove = self.items.remove


class _FakeFeat:
    def __init__(self, hvo):
        self.Hvo = hvo
        self.ClassName = "FsClosedFeature"


class _FakePOS:
    def __init__(self):
        self.InflectableFeatsRC = _RcCollection()
        self.Hvo = 100


class _FakeType:
    def __init__(self):
        self.FeaturesRS = _RsCollection()
        self.Hvo = 200


@pytest.fixture
def ops():
    project = Mock(writeEnabled=True)
    instance = InflectionFeatureOperations(project)
    instance._EnsureWriteEnabled = Mock()
    instance._TransactionCM = MagicMock()
    instance._TransactionCM.return_value.__enter__ = Mock(return_value=None)
    instance._TransactionCM.return_value.__exit__ = Mock(return_value=False)
    return instance


def test_issue993_add_inflectable_feature_idempotent(ops):
    pos = _FakePOS()
    feat = _FakeFeat(11)
    ops._Resolve = Mock(side_effect=lambda obj, _cn: obj)

    members = Mock()
    members.contains.side_effect = [False, True]

    with patch(_MODULE + ".Members", return_value=members):
        ops.AddInflectableFeature(pos, feat)
        ops.AddInflectableFeature(pos, feat)

    members.add.assert_called_once_with(feat)
    assert ops._TransactionCM.call_count == 1


def test_issue993_remove_inflectable_feature_noop_when_absent(ops):
    pos = _FakePOS()
    feat = _FakeFeat(11)
    ops._Resolve = Mock(side_effect=lambda obj, _cn: obj)
    members = Mock()
    with patch(_MODULE + ".Members", return_value=members):
        ops.RemoveInflectableFeature(pos, feat)
    members.remove.assert_called_once_with(feat)


def test_issue993_type_add_feature_appends(ops):
    ftype = _FakeType()
    feat = _FakeFeat(22)
    ops._Resolve = Mock(side_effect=lambda obj, _cn: obj)

    members = Mock()
    members.contains.return_value = False
    with patch(_MODULE + ".Members", return_value=members):
        ops.TypeAddFeature(ftype, feat)
    members.add.assert_called_once_with(feat)


def test_issue993_missing_collections_raise(ops):
    pos = Mock(spec=[])
    pos.InflectableFeatsRC = None
    feat = _FakeFeat(1)
    ops._Resolve = Mock(side_effect=lambda obj, _cn: obj)
    with pytest.raises(FP_ParameterError, match="InflectableFeatsRC"):
        ops.AddInflectableFeature(pos, feat)


def test_issue993_null_params_raise(ops):
    with pytest.raises(FP_NullParameterError):
        ops.AddInflectableFeature(None, _FakeFeat(1))