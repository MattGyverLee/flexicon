#
#   test_issue1039_variant_donotpublish_sync_live.py
#
#   Issue #1039: VariantOperations sync must round-trip owning-entry
#   DoNotPublishInRC / DoNotShowMainEntryInRC. Verified on target_sandbox.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1039_"


@pytest.mark.requires_live_project
class TestIssue1039Live:

    def test_variant_ref_donotpublish_roundtrip(self, target_sandbox):
        p = target_sandbox
        pubs = list(p.Publications.GetAll())
        if not pubs:
            pytest.skip("Target has no publications to reference")
        publication = pubs[0]
        vtype = next(iter(p.Variants.GetAllTypes()), None)
        if vtype is None:
            pytest.skip("Target has no variant types")

        e1 = p.LexEntry.Create(f"{TEST_PREFIX}src")
        p.LexEntry.AddDoNotPublishIn(e1, publication)
        ref1 = p.Variants.Create(e1, f"{TEST_PREFIX}formA", vtype)

        e2 = p.LexEntry.Create(f"{TEST_PREFIX}dst")
        ref2 = p.Variants.Create(e2, f"{TEST_PREFIX}formB", vtype)

        props = p.Variants.GetSyncableProperties(ref1)
        expected = frozenset({str(publication.Guid)})
        assert props.get("DoNotPublishInRC") == expected, props

        p.Variants.ApplySyncableProperties(ref2, props)
        owner2 = p.Variants.GetOwningEntry(ref2)
        got = {str(pub.Guid) for pub in p.LexEntry.GetDoNotPublishIn(owner2)}
        assert got == {str(publication.Guid)}