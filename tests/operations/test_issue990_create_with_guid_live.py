#
#   test_issue990_create_with_guid_live.py
#
#   Live: _CreateWithGuid mints a fresh GUID when the requested one is already
#   in the project (#990). target_sandbox ONLY.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

REQUESTED = "a0985990-0000-4000-8000-000000000001"


@pytest.mark.live_phase("InflectionFeatureOperations", "modify")
def test_create_with_guid_avoids_duplicate_when_guid_taken(target_sandbox):
    from SIL.LCModel import IFsFeatStrucFactory

    sandbox = target_sandbox
    infl_ops = sandbox.InflectionFeatures
    entry = sandbox.LexEntry.Create("TEST_990_entry")
    try:
        sense = entry.SensesOS[0]
        pos = list(sandbox.POS.GetAll())[0]
        stem = sandbox.MSA.CreateStem(sense, pos)

        fs_factory = sandbox.project.ServiceLocator.GetService(IFsFeatStrucFactory)
        with sandbox._TransactionCM("seed feat struc"):
            first = infl_ops._CreateWithGuid(
                fs_factory, guid=REQUESTED, kind="IFsFeatStruc seed"
            )
            stem.MsFeaturesOA = first
        assert str(first.Guid).lower() == REQUESTED.lower()

        with sandbox._TransactionCM("clashing create"):
            second = infl_ops._CreateWithGuid(
                fs_factory, guid=REQUESTED, kind="IFsFeatStruc clash"
            )

        actual = str(second.Guid).lower()
        print("\n#990 clash: requested=%s first=%s second=%s" % (
            REQUESTED, str(first.Guid), actual))
        assert actual != REQUESTED.lower()
        assert sandbox.Object(REQUESTED).Hvo == first.Hvo
    finally:
        sandbox.LexEntry.Delete(entry)