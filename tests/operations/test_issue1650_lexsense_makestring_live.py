#
#   test_issue1650_lexsense_makestring_live.py
#
#   Live gate for issue #1650 SetGloss / SetDefinition MakeString write path.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1650_"


@pytest.mark.requires_live_project
class TestIssue1650LexSenseMakeStringLive:
    @pytest.mark.live_phase("LexSenseOperations", "write")
    def test_set_gloss_and_definition_round_trip(self, target_sandbox):
        sandbox = target_sandbox
        senses = sandbox.Senses
        entry = sandbox.LexEntry.Create(f"{TEST_PREFIX}lemma")
        try:
            sense = senses.Create(entry, f"{TEST_PREFIX}initial_gloss")
            gloss = f"{TEST_PREFIX}updated_gloss"
            definition = f"{TEST_PREFIX}definition text"

            senses.SetGloss(sense, gloss)
            assert senses.GetGloss(sense) == gloss

            senses.SetDefinition(sense, definition)
            assert senses.GetDefinition(sense) == definition
        finally:
            sandbox.LexEntry.Delete(entry)