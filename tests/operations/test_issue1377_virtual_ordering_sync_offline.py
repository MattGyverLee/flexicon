#
#   test_issue1377_virtual_ordering_sync_offline.py
#
#   Offline regression for issue #1377: VirtualOrdering sync properties.
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

pytest.importorskip("clr", reason="FieldWorks/pythonnet runtime required for operations import")

from flexicon.code.exceptions import FP_NullParameterError, FP_ParameterError
from flexicon.code.Shared.VirtualOrderingOperations import VirtualOrderingOperations

_MEMBER_A = "cccccccc-cccc-cccc-cccc-cccccccccccc"
_MEMBER_B = "dddddddd-dddd-dddd-dddd-dddddddddddd"


def _guid_ns(value):
    g = MagicMock()
    g.__str__ = lambda _self: value
    return g


def _make_items_rs(members):
    rs = MagicMock()
    rs.__iter__ = lambda _self: iter(members)
    return rs


def _make_vo(*, field="VisibleComplexFormBackRefs", members=(_MEMBER_A, _MEMBER_B)):
    member_objs = [SimpleNamespace(Guid=_guid_ns(m)) for m in members]
    return SimpleNamespace(
        Guid=_guid_ns("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
        SourceRA=SimpleNamespace(Hvo=42, Guid=_guid_ns("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")),
        Field=field,
        ItemsRS=_make_items_rs(member_objs),
    )


def _make_ops():
    project = MagicMock()
    project.writeEnabled = True
    repo = MagicMock()
    repo.AllInstances.return_value = []
    project.GetService.return_value = repo
    ops = VirtualOrderingOperations(project)
    ops._TransactionCM = MagicMock()
    ops._TransactionCM.return_value.__enter__ = MagicMock(return_value=None)
    ops._TransactionCM.return_value.__exit__ = MagicMock(return_value=False)
    return ops, project


class TestVirtualOrderingGetSyncableProperties:
    def test_exports_field_and_member_guids(self):
        vo = _make_vo()
        ops, _ = _make_ops()

        props = ops.GetSyncableProperties(vo)

        assert props == {
            "Guid": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
            "SourceGuid": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
            "Field": "VisibleComplexFormBackRefs",
            "MemberGuids": [_MEMBER_A, _MEMBER_B],
        }


class TestVirtualOrderingApplySyncableProperties:
    def test_reorders_items_rs(self):
        vo = _make_vo()
        vo.ItemsRS = MagicMock()
        vo.ItemsRS.__iter__ = MagicMock(return_value=iter([]))
        ops, _ = _make_ops()
        obj_a = SimpleNamespace(Guid=_guid_ns(_MEMBER_A))
        obj_b = SimpleNamespace(Guid=_guid_ns(_MEMBER_B))
        ops._Resolve = MagicMock(side_effect=[obj_a, obj_b])

        ops.ApplySyncableProperties(
            vo, {"MemberGuids": [_MEMBER_B, _MEMBER_A]}
        )

        vo.ItemsRS.Clear.assert_called_once()
        assert vo.ItemsRS.Add.call_count == 2
        vo.ItemsRS.Add.assert_any_call(obj_a)
        vo.ItemsRS.Add.assert_any_call(obj_b)

    def test_skips_missing_guids(self, caplog):
        vo = _make_vo(members=())
        vo.ItemsRS = MagicMock()
        vo.ItemsRS.__iter__ = MagicMock(return_value=iter([]))
        ops, _ = _make_ops()

        def _resolve(guid, _expected):
            if guid == _MEMBER_A:
                return SimpleNamespace(Guid=_guid_ns(_MEMBER_A))
            raise FP_ParameterError("missing")

        ops._Resolve = MagicMock(side_effect=_resolve)

        with caplog.at_level("WARNING"):
            ops.ApplySyncableProperties(
                vo, {"MemberGuids": [_MEMBER_A, "00000000-0000-0000-0000-000000000099"]}
            )

        vo.ItemsRS.Clear.assert_called_once()
        assert vo.ItemsRS.Add.call_count == 1
        assert "[WARN] ApplySyncableProperties" in caplog.text

    def test_no_op_when_order_unchanged(self):
        vo = _make_vo()
        ops, _ = _make_ops()

        ops.ApplySyncableProperties(
            vo, {"MemberGuids": [_MEMBER_A, _MEMBER_B]}
        )

        vo.ItemsRS.Clear.assert_not_called()

    def test_rejects_none_vo(self):
        ops, _ = _make_ops()
        with pytest.raises(FP_NullParameterError):
            ops.ApplySyncableProperties(None, {"MemberGuids": []})

    def test_rejects_bad_props_type(self):
        vo = _make_vo()
        ops, _ = _make_ops()
        with pytest.raises(FP_ParameterError):
            ops.ApplySyncableProperties(vo, "bad")