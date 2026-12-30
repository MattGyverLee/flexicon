#
#   test_issue1687_lexsense_getsource_wshandle_live.py
#
#   Live verification for issue #1687: LexSenseOperations.GetSource wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1687_"


class TestIssue1687LexSenseGetSourceWsHandle:
    @pytest.mark.live_phase("LexSenseOperations", "write")
    def test_getsource_respects_explicit_writing_system(self, target_sandbox):
        entry = target_sandbox.LexEntry.Create(f"{TEST_PREFIX}entry", f"{TEST_PREFIX}gloss")
        senses = list(target_sandbox.Senses.GetAll(entry))
        assert senses
        sense = senses[0]
        op = target_sandbox.Senses

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}src"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        try:
            op.SetSource(sense, marker, ws_anal)
            assert op.GetSource(sense, ws_anal) == marker
            if other_ws != ws_anal:
                assert op.GetSource(sense, other_ws) == ""
        finally:
            target_sandbox.LexEntry.Delete(entry)