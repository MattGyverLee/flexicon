#
#   test_issue1008_translation_guid_clash_offline.py
#
#   #1008: create-row translation GUID clashes and malformed GUIDs warn and
#   receive a fresh identity so sync paths do not see FP_ParameterError.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import contextlib
import sys
from types import SimpleNamespace as NS

import pytest

from tests.operations import test_issue985_986_translations_offline as t985

G1 = t985.G1


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def test_same_project_copy_payload_does_not_raise():
    """GetSyncableProperties + apply onto a second example when GUIDs clash."""
    ops = t985._ops(used=[G1])
    source = t985._example(t985._trans(G1, "source gloss"))
    payload = ops.GetSyncableProperties(source)
    target = t985._example()
    ops.ApplySyncableProperties(target, payload)
    rows = t985._rows(target)
    assert len(rows) == 1
    assert rows[0][1] == "source gloss"
    assert rows[0][0] != G1


def test_planning_is_atomic_before_any_factory_call():
    ops = t985._ops(types=())
    target = t985._example(t985._trans(G1, "keep"))
    before = t985._rows(target)
    with pytest.raises(Exception):
        t985._apply(ops, target, t985._row(G2, type_guid=None))
    assert t985._rows(target) == before
    assert ops.factory.calls == []