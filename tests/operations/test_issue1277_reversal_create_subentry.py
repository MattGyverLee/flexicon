#
#   test_issue1277_reversal_create_subentry.py
#
#   Issue #1277: ReversalIndexEntryOperations.CreateSubentry attaches
#   new entries to parent.SubentriesOS. Offline mocks only; live tests in
#   test_issue1277_reversal_create_subentry_live.py.
#
#   Copyright 2026
#

import contextlib
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def subentry_ops(monkeypatch):
    from flexicon.code.FLExProject import FP_ParameterError
    from flexicon.code.Reversal.ReversalIndexEntryOperations import (
        ReversalIndexEntryOperations,
    )

    monkeypatch.setattr(
        "flexicon.code.FLExProject.FP_ParameterError", FP_ParameterError, raising=False
    )
    project = MagicMock()
    project.writeEnabled = True
    project.WSHandle.return_value = 10
    ops = ReversalIndexEntryOperations(project)
    monkeypatch.setattr(
        ops, "_TransactionCM", lambda _label: contextlib.nullcontext()
    )

    parent = MagicMock(ClassName="ReversalIndexEntry", Hvo=1001, IsValidObject=True)
    parent.SubentriesOS = MagicMock()
    parent.ReversalIndex = MagicMock(WritingSystem="en")
    ops._Resolve = MagicMock(return_value=parent)
    monkeypatch.setattr(ops, "_ReversalIndexEntryOperations__GetEntryWS", lambda _e: 10)

    created = MagicMock()
    ops._CreateWithGuid = MagicMock(return_value=created)
    ops.project.project.ServiceLocator.GetService = MagicMock()

    return ops, parent, created


class TestIssue1277CreateSubentryOffline:
    def test_empty_form_raises_before_mutation(self, subentry_ops):
        from flexicon.code.FLExProject import FP_ParameterError

        ops, parent, _ = subentry_ops
        with pytest.raises(FP_ParameterError):
            ops.CreateSubentry(parent, "   ")
        parent.SubentriesOS.Add.assert_not_called()

    def test_adds_to_parent_subentries_os(self, subentry_ops, monkeypatch):
        ops, parent, created = subentry_ops
        monkeypatch.setattr(
            "flexicon.code.Reversal.ReversalIndexEntryOperations.TsStringUtils.MakeString",
            lambda text, ws: MagicMock(),
        )
        result = ops.CreateSubentry(parent, "run away")
        assert result is created
        parent.SubentriesOS.Add.assert_called_once_with(created)

    def test_method_is_operations_method(self, subentry_ops):
        from flexicon.code.Reversal.ReversalIndexEntryOperations import (
            ReversalIndexEntryOperations,
        )

        assert hasattr(ReversalIndexEntryOperations, "CreateSubentry")