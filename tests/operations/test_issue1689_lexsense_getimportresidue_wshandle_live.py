#
#   test_issue1689_lexsense_getimportresidue_wshandle_live.py
#
#   Live verification for issue #1689: LexSenseOperations.GetImportResidue wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1689_"


class TestIssue1689LexSenseGetImportResidueWsHandle:
    @pytest.mark.live_phase("LexSenseOperations", "write")
    def test_getimportresidue_respects_explicit_writing_system(self, target_sandbox):
        entry = target_sandbox.LexEntry.Create(f"{TEST_PREFIX}entry", f"{TEST_PREFIX}gloss")
        senses = list(target_sandbox.Senses.GetAll(entry))
        assert senses
        sense = senses[0]
        op = target_sandbox.Senses

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}residue"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        try:
            op.SetImportResidue(sense, marker, ws_anal)
            assert op.GetImportResidue(sense, ws_anal) == marker
            if other_ws != ws_anal:
                assert op.GetImportResidue(sense, other_ws) == ""
        finally:
            target_sandbox.LexEntry.Delete(entry)