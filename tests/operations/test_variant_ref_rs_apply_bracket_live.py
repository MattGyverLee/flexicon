#
#   test_variant_ref_rs_apply_bracket_live.py
#
#   Live gate for the ILexEntryRef reference-sequence apply path
#   (VariantOperations.__ApplyEntryRefReferenceSequence, reached through
#   ApplySyncableProperties). The helper now opens its own transaction
#   bracket, which joins the caller's when nested. The #884 live gate skips
#   on Target (no entry refs), so this test creates the variant it needs.
#
#   Verified on target_sandbox (tempdir copy only).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

pytestmark = pytest.mark.requires_live_project


class TestVariantRefRsApplyLive:
    def test_apply_variant_entry_types_rs_replaces_and_reads_back(
        self, target_sandbox
    ):
        p = target_sandbox
        types = list(p.Variants.GetAllTypes())
        if len(types) < 2:
            pytest.skip("Target needs at least two variant types")
        first, second = types[0], types[1]

        entry = p.LexEntry.Create("TEST_variant_base", "stem")
        ref = p.Variants.Create(entry, "TEST_variant_form", first)

        before = [str(t.Guid) for t in ref.VariantEntryTypesRS]
        assert before == [str(first.Guid)]

        p.Variants.ApplySyncableProperties(
            ref, {"variant_entry_types_rs": [str(second.Guid), str(first.Guid)]}
        )

        # Re-query the ref from the LCM rather than trusting the handle.
        reread = cast_to_concrete(p.Object(ref.Hvo))
        after = [str(t.Guid) for t in reread.VariantEntryTypesRS]
        assert after == [str(second.Guid), str(first.Guid)]
