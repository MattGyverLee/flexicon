#
#   test_issue1373_virtual_ordering_offline.py
#
#   Offline regression for issue #1373: VirtualOrdering read surface.
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

pytest.importorskip("clr", reason="FieldWorks/pythonnet runtime required for operations import")

from flexicon.code.exceptions import FP_NullParameterError, FP_ParameterError
from flexicon.code.Shared.VirtualOrderingOperations import VirtualOrderingOperations

_ORDERING_GUID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
_SOURCE_GUID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
_MEMBER_A = "cccccccc-cccc-cccc-cccc-cccccccccccc"
_MEMBER_B = "dddddddd-dddd-dddd-dddd-dddddddddddd"


def _guid_ns(value):
    g = MagicMock()
    g.__str__ = lambda _self: value
    return g


def _make_vo(*, field="VisibleComplexFormBackRefs", members=(_MEMBER_A, _MEMBER_B)):
    member_objs = [SimpleNamespace(Guid=_guid_ns(m)) for m in members]
    source = SimpleNamespace(Hvo=42, Guid=_guid_ns(_SOURCE_GUID))
    return SimpleNamespace(
        Hvo=7,
        Guid=_guid_ns(_ORDERING_GUID),
        SourceRA=source,
        Field=field,
        ItemsRS=member_objs,
    )


def _make_ops(instances):
    project = MagicMock()
    repo = MagicMock()
    repo.AllInstances.return_value = instances
    project.GetService.return_value = repo
    ops = VirtualOrderingOperations(project)
    return ops, project, repo


class TestVirtualOrderingDescriptor:
    def test_get_descriptor_shape(self):
        vo = _make_vo()
        ops, _, _ = _make_ops([vo])

        desc = ops.GetDescriptor(vo)

        assert desc == {
            "guid": _ORDERING_GUID,
            "source_guid": _SOURCE_GUID,
            "field": "VisibleComplexFormBackRefs",
            "member_guids": [_MEMBER_A, _MEMBER_B],
        }

    def test_get_descriptor_rejects_none(self):
        ops, _, _ = _make_ops([])
        with pytest.raises(FP_NullParameterError):
            ops.GetDescriptor(None)

    def test_get_descriptor_rejects_non_vo(self):
        ops, _, _ = _make_ops([])
        with pytest.raises(FP_ParameterError):
            ops.GetDescriptor(SimpleNamespace(Guid=_guid_ns("x")))


class TestVirtualOrderingQueries:
    def test_get_all_uses_repository(self):
        vo = _make_vo()
        ops, project, repo = _make_ops([vo])

        result = list(ops.GetAll())

        project.GetService.assert_called_once()
        repo.AllInstances.assert_called_once()
        assert result == [vo]

    def test_get_by_source_filters_source_ra(self):
        vo_a = _make_vo()
        vo_b = _make_vo(field="OtherField")
        vo_b.SourceRA = SimpleNamespace(Hvo=99, Guid=_guid_ns("eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee"))
        ops, _, _ = _make_ops([vo_a, vo_b])

        matches = ops.GetBySource(vo_a.SourceRA)

        assert matches == [vo_a]

    def test_get_by_source_rejects_none(self):
        ops, _, _ = _make_ops([])
        with pytest.raises(FP_NullParameterError):
            ops.GetBySource(None)


def test_source_declares_ivirtualordering_repository():
    from pathlib import Path

    src = Path(__file__).resolve().parents[2] / "flexicon" / "code" / "Shared" / "VirtualOrderingOperations.py"
    text = src.read_text(encoding="utf-8")
    assert "IVirtualOrderingRepository" in text
    assert "ItemsRS" in text
    assert "SourceRA" in text