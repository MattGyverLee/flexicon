#
#   test_issue1685_datanotebook_getcontent_wshandle_live.py
#
#   Live verification for issue #1685: DataNotebookOperations.GetContent wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1685_"


class TestIssue1685DataNotebookGetContentWsHandle:
    @pytest.mark.live_phase("DataNotebookOperations", "write")
    def test_getcontent_respects_explicit_writing_system(self, target_sandbox):
        op = target_sandbox.DataNotebook
        title = f"{TEST_PREFIX}notebook"
        rec = op.Create(title)
        assert rec is not None

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}body"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        try:
            op.SetContent(rec, marker, ws_anal)
            assert op.GetContent(rec, ws_anal) == marker
            if other_ws != ws_anal:
                assert op.GetContent(rec, other_ws) == ""
        finally:
            op.Delete(rec)