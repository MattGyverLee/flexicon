#
#   test_issue1383_virtual_ordering_getbyfield_offline.py
#
#   Offline regression for issue #1383: VirtualOrdering GetByField.
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

pytest.importorskip("clr", reason="FieldWorks/pythonnet runtime required for operations import")

from flexicon.code.exceptions import FP_NullParameterError, FP_ParameterError
from flexicon.code.Shared.VirtualOrderingOperations import VirtualOrderingOperations

_SOURCE_GUID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"


def _guid_ns(value):
    g = MagicMock()
    g.__str__ = lambda _self: value
    return g


def _make_vo(*, field="VisibleComplexFormBackRefs", source_hvo=42):
    source = SimpleNamespace(Hvo=source_hvo, Guid=_guid_ns(_SOURCE_GUID))
    return SimpleNamespace(
        Hvo=7,
        Guid=_guid_ns("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
        SourceRA=source,
        Field=field,
        ItemsRS=[],
    )


def _make_ops(instances):
    project = MagicMock()
    repo = MagicMock()
    repo.AllInstances.return_value = instances
    project.GetService.return_value = repo
    return VirtualOrderingOperations(project), project


class TestVirtualOrderingGetByField:
    def test_returns_matching_row(self):
        vo = _make_vo()
        ops, _ = _make_ops([vo])

        found = ops.GetByField(vo.SourceRA, "VisibleComplexFormBackRefs")

        assert found is vo

    def test_returns_none_when_field_differs(self):
        vo = _make_vo()
        ops, _ = _make_ops([vo])

        assert ops.GetByField(vo.SourceRA, "Subentries") is None

    def test_strips_field_whitespace(self):
        vo = _make_vo(field="Subentries")
        ops, _ = _make_ops([vo])

        found = ops.GetByField(vo.SourceRA, "  Subentries  ")

        assert found is vo

    def test_rejects_none_source(self):
        ops, _ = _make_ops([])
        with pytest.raises(FP_NullParameterError):
            ops.GetByField(None, "Subentries")

    def test_rejects_none_field(self):
        vo = _make_vo()
        ops, _ = _make_ops([vo])
        with pytest.raises(FP_NullParameterError):
            ops.GetByField(vo.SourceRA, None)

    def test_rejects_blank_field(self):
        vo = _make_vo()
        ops, _ = _make_ops([vo])
        with pytest.raises(FP_ParameterError):
            ops.GetByField(vo.SourceRA, "   ")