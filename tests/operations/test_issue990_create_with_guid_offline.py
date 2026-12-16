#
#   test_issue990_create_with_guid_offline.py
#
#   _CreateWithGuid / _CreateOwnedWithGuid must not call Create(Guid) when the
#   GUID is already in the project -- some factories accept the clash (#990).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import contextlib
import uuid
from types import SimpleNamespace as NS

import pytest

G_EXISTING = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
G_NEW = "bbbbbbbb-bbbb-cccc-dddd-eeeeeeeeeeee"


class _ClashFactory:
    """Like ICmTranslationFactory: Create(Guid) succeeds even when taken."""

    def __init__(self):
        self.calls = []

    def Create(self, *args):
        self.calls.append(args)
        if not args:
            return NS(Guid=str(uuid.uuid4()))
        guid = args[0]
        return NS(Guid=str(guid))


def _ops(existing_guid=None):
    from flexicon.code.BaseOperations import BaseOperations
    from flexicon.code.FLExProject import FP_ParameterError

    def _object(guid):
        if existing_guid and str(guid).lower() == existing_guid.lower():
            return NS(Guid=guid)
        raise FP_ParameterError("missing")

    project = NS(writeEnabled=True, Object=_object)
    ops = BaseOperations(project)
    ops._TransactionCM = lambda label: contextlib.nullcontext()
    return ops


class TestCreateWithGuidClash:
    def test_does_not_call_create_guid_when_guid_in_use(self):
        ops = _ops(G_EXISTING)
        factory = _ClashFactory()
        created = ops._CreateWithGuid(factory, guid=G_EXISTING, kind="probe")
        assert factory.calls == [()]
        assert str(created.Guid).lower() != G_EXISTING.lower()

    def test_preserves_guid_when_free(self):
        ops = _ops()
        factory = _ClashFactory()
        created = ops._CreateWithGuid(factory, guid=G_NEW, kind="probe")
        assert len(factory.calls) == 1 and len(factory.calls[0]) == 1
        assert str(factory.calls[0][0]).lower() == G_NEW.lower()
        assert str(created.Guid).lower() == G_NEW.lower()


class TestCreateOwnedWithGuidClash:
    def test_skips_create_guid_owner_when_guid_in_use(self):
        ops = _ops(G_EXISTING)
        factory = _ClashFactory()
        attached = []

        def attach(obj):
            attached.append(obj)

        owner = NS()
        created = ops._CreateOwnedWithGuid(
            factory, G_EXISTING, owner, attach, kind="probe"
        )
        assert factory.calls == [()]
        assert attached == [created]
        assert str(created.Guid).lower() != G_EXISTING.lower()