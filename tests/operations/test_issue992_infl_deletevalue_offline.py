#
#   test_issue992_infl_deletevalue_offline.py
#
#   Offline coverage for issue #992 InflectionFeatureOperations.DeleteValue.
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
    / "test_issue992_infl_deletevalue_hvo_live.py"
)


def _delete_value_block(text: str) -> str:
    start = text.index("def DeleteValue(self, value_or_hvo):")
    next_def = text.find("\n    @OperationsMethod", start + 1)
    return text[start:next_def] if next_def != -1 else text[start:]


def test_issue992_delete_value_does_not_silently_return_on_bad_owner():
    block = _delete_value_block(INFL_OPS.read_text(encoding="utf-8"))
    assert "issue #992" in block
    assert "ReferringObjects" in block
    assert "delete inflection feature value" in block.lower()
    # Must raise, not bare return on cast failure
    assert "raise FP_ParameterError" in block
    bad_owner_snippet = block[block.index("IFsClosedFeature(owner)") :]
    assert "return\n" not in bad_owner_snippet.split("members =")[0]


def test_issue992_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #992"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "DeleteValue" in body


class _FakeCollection:
    def __init__(self, items):
        self._items = list(items)
        self.Count = len(self._items)

    def __iter__(self):
        return iter(self._items)


class _FakeValue:
    def __init__(self, hvo, owner, refs=None):
        self.Hvo = hvo
        self.Owner = owner
        self.ReferringObjects = refs or _FakeCollection([])


class _FakeClosedFeature:
    def __init__(self, values):
        self.ClassName = "FsClosedFeature"
        self.ValuesOC = values


@pytest.fixture
def write_ops():
    project = Mock()
    project.writeEnabled = True
    ops = InflectionFeatureOperations(project)
    ops._EnsureWriteEnabled = Mock()
    ops._TransactionCM = MagicMock()
    ops._TransactionCM.return_value.__enter__ = Mock(return_value=None)
    ops._TransactionCM.return_value.__exit__ = Mock(return_value=False)
    return ops, project


def test_issue992_delete_value_removes_member(write_ops):
    ops, _ = write_ops
    feat = _FakeClosedFeature(values=[])
    val = _FakeValue(42, feat)
    feat.ValuesOC = [val]

    members = Mock()
    members.get.return_value = val
    ops._Resolve = Mock(return_value=val)
    ops._Members = Mock(return_value=members)

    with patch(_MODULE + ".IFsClosedFeature", side_effect=lambda o: o):
        ops.DeleteValue(val)

    members.remove.assert_called_once_with(val)
    ops._TransactionCM.assert_called_once()


def test_issue992_delete_value_raises_when_referenced(write_ops):
    ops, _ = write_ops
    feat = _FakeClosedFeature(values=[])
    refs = _FakeCollection([Mock()])
    val = _FakeValue(7, feat, refs=refs)
    ops._Resolve = Mock(return_value=val)

    with patch(_MODULE + ".IFsClosedFeature", side_effect=lambda o: o):
        with pytest.raises(FP_ParameterError, match="ReferringObjects"):
            ops.DeleteValue(val)


def test_issue992_delete_value_raises_when_owner_missing(write_ops):
    ops, _ = write_ops
    val = _FakeValue(1, owner=None)
    ops._Resolve = Mock(return_value=val)

    with pytest.raises(FP_ParameterError, match="no Owner"):
        ops.DeleteValue(val)


def test_issue992_delete_value_none_raises_null(write_ops):
    ops, _ = write_ops
    with pytest.raises(FP_NullParameterError):
        ops.DeleteValue(None)