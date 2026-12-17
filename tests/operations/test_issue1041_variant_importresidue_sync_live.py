#
#   test_issue1041_variant_importresidue_sync_live.py
#
#   Issue #1041: VariantOperations sync must round-trip owning-entry
#   ImportResidue. Verified on target_sandbox.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1041_"


@pytest.mark.requires_live_project
class TestIssue1041Live:

    def test_variant_ref_import_residue_roundtrip(self, target_sandbox):
        p = target_sandbox
        vtype = next(iter(p.Variants.GetAllTypes()), None)
        if vtype is None:
            pytest.skip("Target has no variant types")

        residue_text = f"{TEST_PREFIX}lift-residue"
        e1 = p.LexEntry.Create(f"{TEST_PREFIX}src")
        p.LexEntry.SetImportResidue(e1, residue_text)
        ref1 = p.Variants.Create(e1, f"{TEST_PREFIX}formA", vtype)

        e2 = p.LexEntry.Create(f"{TEST_PREFIX}dst")
        ref2 = p.Variants.Create(e2, f"{TEST_PREFIX}formB", vtype)

        props = p.Variants.GetSyncableProperties(ref1)
        assert props.get("ImportResidue"), props

        p.Variants.ApplySyncableProperties(ref2, {"ImportResidue": props["ImportResidue"]})
        owner2 = p.Variants.GetOwningEntry(ref2)
        assert p.LexEntry.GetImportResidue(owner2) == residue_text