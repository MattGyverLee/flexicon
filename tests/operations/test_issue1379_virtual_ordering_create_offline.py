#
#   test_issue1379_virtual_ordering_create_offline.py
#
#   Offline regression for issue #1379: VirtualOrdering Create.
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

pytest.importorskip("clr", reason="FieldWorks/pythonnet runtime required for operations import")

from flexicon.code.exceptions import FP_NullParameterError, FP_ParameterError
from flexicon.code.Shared.VirtualOrderingOperations import VirtualOrderingOperations

_FIELD = "VisibleComplexFormBackRefs"
_SOURCE_GUID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"


def _make_source():
    return SimpleNamespace(Hvo=42, Guid=MagicMock(__str__=lambda _s: _SOURCE_GUID))


def _make_ops(*, existing_for_source=None, create_returns=None):
    project = MagicMock()
    project.writeEnabled = True
    project.project.ServiceLocator.GetService.return_value = MagicMock()

    repo = MagicMock()
    repo.AllInstances.return_value = existing_for_source or []
    project.GetService.return_value = repo

    ops = VirtualOrderingOperations(project)
    ops._Resolve = MagicMock(side_effect=lambda obj, _kind: obj)
    ops._TransactionCM = MagicMock()
    ops._TransactionCM.return_value.__enter__ = MagicMock(return_value=None)
    ops._TransactionCM.return_value.__exit__ = MagicMock(return_value=False)

    if create_returns is not None:
        ops._CreateWithGuid = MagicMock(return_value=create_returns)
    return ops, project


class TestVirtualOrderingCreate:
    def test_create_sets_source_and_field(self):
        new_vo = SimpleNamespace(SourceRA=None, Field=None, ItemsRS=[])
        ops, project = _make_ops(create_returns=new_vo)
        source = _make_source()

        result = ops.Create(source, _FIELD)

        assert result is new_vo
        assert new_vo.SourceRA is source
        assert new_vo.Field == _FIELD
        project.project.ServiceLocator.GetService.assert_called_once()
        ops._CreateWithGuid.assert_called_once()

    def test_create_rejects_duplicate_field_on_source(self):
        existing = SimpleNamespace(
            SourceRA=_make_source(),
            Field=_FIELD,
            ItemsRS=[],
            Guid=MagicMock(__str__=lambda _s: "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
        )
        ops, _ = _make_ops(existing_for_source=[existing])

        with pytest.raises(FP_ParameterError, match="already exists"):
            ops.Create(_make_source(), _FIELD)

    def test_create_rejects_empty_field(self):
        ops, _ = _make_ops()
        with pytest.raises(FP_ParameterError, match="empty"):
            ops.Create(_make_source(), "   ")

    def test_create_rejects_none_source(self):
        ops, _ = _make_ops()
        with pytest.raises(FP_NullParameterError):
            ops.Create(None, _FIELD)

    def test_create_rejects_none_field(self):
        ops, _ = _make_ops()
        with pytest.raises(FP_NullParameterError):
            ops.Create(_make_source(), None)