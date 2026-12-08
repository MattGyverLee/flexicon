#
#   test_variant_delete_membership.py
#
#   VariantOperations.Delete and EntryRefsOS membership by HVO (decision
#   record docs/decisions/01-collection-membership.md, decision 6; issue
#   #896). Delete of a reference that is not in its owner's EntryRefsOS now
#   raises FP_ParameterError, where it used to be a silent no-op.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import contextlib
from types import SimpleNamespace

import pytest

from flexicon.code.exceptions import FP_ParameterError
from flexicon.code.Lexicon.VariantOperations import VariantOperations
from tests.operations.test_collection_membership import (
    FakeCollection,
    FakeObject,
    FakeOwner,
)


def _ops(owner, ref):
    ops = VariantOperations(SimpleNamespace(writeEnabled=True))
    # The variant resolves to ref; the owner (via _Members) to itself.
    ops._Resolve = lambda x, *_a, **_k: owner if x is owner else ref
    ops._GetTypedOwner = lambda _obj: owner
    ops._TransactionCM = lambda _label: contextlib.nullcontext()
    return ops


class TestVariantDeleteMembership:
    def test_delete_removes_the_reference_through_another_proxy(self):
        owner = FakeOwner(EntryRefsOS=FakeCollection("OS", [10, 20]))
        _ops(owner, FakeObject(20)).Delete(FakeObject(20))
        assert owner.EntryRefsOS.hvos() == [10]

    def test_delete_of_a_reference_not_in_entryrefsos_raises(self):
        owner = FakeOwner(EntryRefsOS=FakeCollection("OS", [10]))
        with pytest.raises(FP_ParameterError, match="EntryRefsOS"):
            _ops(owner, FakeObject(99)).Delete(FakeObject(99))
        assert owner.EntryRefsOS.hvos() == [10]
