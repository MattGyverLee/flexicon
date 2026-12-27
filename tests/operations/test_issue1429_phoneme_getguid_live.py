#
#   test_issue1429_phoneme_getguid_live.py
#
#   Live gate for issue #1429 PhonemeOperations.GetGuid.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1429_"


@pytest.mark.requires_live_project
class TestIssue1429PhonemeGetGuidLive:
    """GetGuid must read the LCM Guid before and after Duplicate."""

    @pytest.mark.live_phase("PhonemeOperations", "read")
    def test_getguid_matches_lcm_and_duplicate_gets_new_guid(self, target_sandbox):
        phoneme_ops = target_sandbox.Phonemes
        repr_text = f"{TEST_PREFIX}/x/"

        phoneme = None
        dup = None
        try:
            phoneme = phoneme_ops.Create(repr_text)
            guid = phoneme_ops.GetGuid(phoneme)
            assert guid == phoneme.Guid

            dup = phoneme_ops.Duplicate(phoneme, deep=False)
            dup_guid = phoneme_ops.GetGuid(dup)
            assert dup_guid == dup.Guid
            assert dup_guid != guid
        finally:
            for obj in (dup, phoneme):
                if obj is not None:
                    try:
                        phoneme_ops.Delete(obj)
                    except Exception:
                        pass