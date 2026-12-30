#
#   test_issue1659_lexsense_find_wshandle_live.py
#
#   Live gate for issue #1659: Senses.Find reaches LCM gloss reads.
#
#   Copyright 2026
#

import pytest

TEST_PREFIX = "TEST_1659_"


@pytest.mark.requires_live_project
class TestIssue1659LexSenseFindLive:
    @pytest.mark.live_phase("LexSenseOperations", "read")
    def test_find_returns_created_sense_by_gloss(self, target_sandbox):
        entry = target_sandbox.LexEntry.Create(f"{TEST_PREFIX}entry")
        gloss = f"{TEST_PREFIX}gloss"
        try:
            sense = target_sandbox.Senses.Create(entry, gloss)
            found = target_sandbox.Senses.Find(gloss)
            assert found is not None
            assert found.Hvo == sense.Hvo
        finally:
            target_sandbox.LexEntry.Delete(entry)