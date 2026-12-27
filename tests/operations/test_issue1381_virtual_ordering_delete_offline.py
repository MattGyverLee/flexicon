#
#   test_issue1381_virtual_ordering_delete_offline.py
#
#   Offline regression for issue #1381: VirtualOrdering Delete.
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
_VO_GUID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"


def _make_vo(*, hvo=99):
    vo = SimpleNamespace(
        Hvo=hvo,
        SourceRA=SimpleNamespace(Hvo=42),
        Field=_FIELD,
        ItemsRS=[],
        Guid=MagicMock(__str__=lambda _s: _VO_GUID),
    )
    vo.Delete = MagicMock()
    return vo


def _make_ops(*, repository_instances):
    project = MagicMock()
    project.writeEnabled = True
    repo = MagicMock()
    repo.AllInstances.return_value = repository_instances
    project.GetService.return_value = repo

    ops = VirtualOrderingOperations(project)
    ops._Resolve = MagicMock(side_effect=lambda obj, _kind: obj)
    ops._TransactionCM = MagicMock()
    ops._TransactionCM.return_value.__enter__ = MagicMock(return_value=None)
    ops._TransactionCM.return_value.__exit__ = MagicMock(return_value=False)
    return ops


class TestVirtualOrderingDelete:
    def test_delete_calls_icmobject_delete_on_repository_member(self):
        vo = _make_vo()
        ops = _make_ops(repository_instances=[vo])

        ops.Delete(vo)

        vo.Delete.assert_called_once()
        ops._TransactionCM.assert_called_once_with("Delete VirtualOrdering")

    def test_delete_not_found_raises(self):
        vo = _make_vo()
        other = _make_vo(hvo=100)
        ops = _make_ops(repository_instances=[other])

        with pytest.raises(FP_ParameterError, match="not found"):
            ops.Delete(vo)

    def test_delete_rejects_missing_shape(self):
        bare = SimpleNamespace(Hvo=99)
        ops = _make_ops(repository_instances=[bare])

        with pytest.raises(FP_ParameterError, match="SourceRA"):
            ops.Delete(bare)

    def test_delete_rejects_none(self):
        ops = _make_ops(repository_instances=[])
        with pytest.raises(FP_NullParameterError):
            ops.Delete(None)