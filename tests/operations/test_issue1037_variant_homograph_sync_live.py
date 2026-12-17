#
#   test_issue1037_variant_homograph_sync_live.py
#
#   Issue #1037: VariantOperations sync must round-trip owning-entry HomographNumber.
#   Verified on target_sandbox (tempdir copy only).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

TEST_PREFIX = "TEST_"


@pytest.mark.requires_live_project
class TestIssue1037Live:

    def test_variant_ref_homograph_number_roundtrip(self, target_sandbox):
        p = target_sandbox
        vtype = next(iter(p.Variants.GetAllTypes()), None)
        if vtype is None:
            pytest.skip("Target has no variant types")

        e1 = p.LexEntry.Create(f"{TEST_PREFIX}e1037a")
        p.LexEntry.SetHomographNumber(e1, 2)
        ref1 = p.Variants.Create(e1, f"{TEST_PREFIX}formA", vtype)
        e2 = p.LexEntry.Create(f"{TEST_PREFIX}e1037b")
        ref2 = p.Variants.Create(e2, f"{TEST_PREFIX}placeholder", vtype)

        props = p.Variants.GetSyncableProperties(ref1)
        assert props.get("HomographNumber") == 2, props

        p.Variants.ApplySyncableProperties(ref2, props)
        assert p.LexEntry.GetHomographNumber(e2) == 2