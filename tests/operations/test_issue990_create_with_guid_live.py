#
#   test_issue990_create_with_guid_live.py
#
#   Live: _CreateWithGuid / _CreateOwnedWithGuid mint a fresh GUID when the
#   requested one is already in the project (#990). target_sandbox ONLY.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

REQUESTED_FS = "a0985990-0000-4000-8000-000000000001"
REQUESTED_ENTRY = "a0985990-0000-4000-8000-000000000002"


@pytest.mark.live_phase("InflectionFeatureOperations", "modify")
def test_create_with_guid_avoids_duplicate_when_guid_taken(target_sandbox):
    from SIL.LCModel import IFsFeatStrucFactory

    sandbox = target_sandbox
    infl_ops = sandbox.InflectionFeatures
    entry = sandbox.LexEntry.Create("TEST_990_entry")
    entry_b = None
    try:
        sense = entry.SensesOS[0]
        pos = list(sandbox.POS.GetAll())[0]
        stem = sandbox.MSA.CreateStem(sense, pos)

        fs_factory = sandbox.project.ServiceLocator.GetService(IFsFeatStrucFactory)
        with sandbox._TransactionCM("seed feat struc"):
            first = infl_ops._CreateWithGuid(
                fs_factory, guid=REQUESTED_FS, kind="IFsFeatStruc seed"
            )
            stem.MsFeaturesOA = first
        assert str(first.Guid).lower() == REQUESTED_FS.lower()

        with sandbox._TransactionCM("clashing create"):
            second = infl_ops._CreateWithGuid(
                fs_factory, guid=REQUESTED_FS, kind="IFsFeatStruc clash"
            )
            entry_b = sandbox.LexEntry.Create("TEST_990_entry_b")
            sense_b = entry_b.SensesOS[0]
            stem_b = sandbox.MSA.CreateStem(sense_b, pos)
            stem_b.MsFeaturesOA = second

        actual = str(sandbox.Object(second.Hvo).Guid).lower()
        print("\n#990 IFsFeatStruc clash: requested=%s first=%s second=%s" % (
            REQUESTED_FS, str(first.Guid), actual))
        assert actual != "00000000-0000-0000-0000-000000000000"
        assert actual != REQUESTED_FS.lower()
        assert sandbox.Object(REQUESTED_FS).Hvo == first.Hvo
    finally:
        if entry_b is not None:
            sandbox.LexEntry.Delete(entry_b)
        sandbox.LexEntry.Delete(entry)


@pytest.mark.live_phase("LexEntryOperations", "add")
def test_lex_entry_create_avoids_duplicate_guid_when_guid_taken(target_sandbox):
    """LexEntry.Create uses _CreateOwnedWithGuid -- second create must not reuse the GUID."""
    sandbox = target_sandbox
    first = None
    second = None
    try:
        first = sandbox.LexEntry.Create("TEST_990_entry_a", guid=REQUESTED_ENTRY)
        assert str(first.Guid).lower() == REQUESTED_ENTRY.lower()

        second = sandbox.LexEntry.Create("TEST_990_entry_b", guid=REQUESTED_ENTRY)

        second_guid = str(sandbox.Object(second.Hvo).Guid).lower()
        resolved = sandbox.Object(REQUESTED_ENTRY)
        print(
            "\n#990 ILexEntry clash: requested=%s first_hvo=%s second_guid=%s resolved_hvo=%s"
            % (REQUESTED_ENTRY, first.Hvo, second_guid, resolved.Hvo)
        )
        assert second_guid != REQUESTED_ENTRY.lower()
        assert resolved.Hvo == first.Hvo
    finally:
        for entry in (second, first):
            if entry is not None:
                sandbox.LexEntry.Delete(entry)