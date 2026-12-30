#
#   test_issue1681_datanotebook_gettitle_wshandle_live.py
#
#   Live verification for issue #1681: DataNotebookOperations.GetTitle wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1681_"


class TestIssue1681DataNotebookGetTitleWsHandle:
    @pytest.mark.live_phase("DataNotebookOperations", "write")
    def test_gettitle_respects_explicit_writing_system(self, target_sandbox):
        op = target_sandbox.DataNotebook
        title = f"{TEST_PREFIX}notebook_title"
        rec = op.Create(title)
        assert rec is not None

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}tagged_title"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        original = op.GetTitle(rec, ws_anal)
        try:
            op.SetTitle(rec, marker, ws_anal)
            assert op.GetTitle(rec, ws_anal) == marker
            if other_ws != ws_anal:
                assert op.GetTitle(rec, other_ws) == ""
        finally:
            op.Delete(rec)