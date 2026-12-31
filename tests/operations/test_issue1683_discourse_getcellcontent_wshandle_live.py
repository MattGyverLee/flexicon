#
#   test_issue1683_discourse_getcellcontent_wshandle_live.py
#
#   Live verification for issue #1683: GetCellContent bare ITsString wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1683_"


class TestIssue1683DiscourseGetCellContentWsHandle:
    @pytest.mark.live_phase("DiscourseOperations", "read")
    def test_getcellcontent_bare_label_respects_writing_system(self, sena3_sandbox):
        """Use a chart row Label (bare ITsString) when discourse charts exist."""
        discourse = sena3_sandbox.Discourse
        texts = list(sena3_sandbox.Texts.GetAll())
        if not texts:
            pytest.skip("No texts in Sena 3 sandbox")

        marker = f"{TEST_PREFIX}cell_label"
        ws_anal = sena3_sandbox.project.DefaultAnalWs
        other_ws = ws_anal
        for ws_def in sena3_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        for text in texts:
            charts = list(discourse.GetAllCharts(text))
            for chart in charts:
                for row in discourse.GetRows(chart):
                    for cell in discourse.GetCells(row):
                        if not hasattr(cell, "Label"):
                            continue
                        if hasattr(cell.Label, "set_String"):
                            continue
                        try:
                            discourse.SetCellContent(cell, marker, ws_anal)
                            assert discourse.GetCellContent(cell, ws_anal) == marker
                            if other_ws != ws_anal:
                                assert discourse.GetCellContent(cell, other_ws) == ""
                        finally:
                            discourse.SetCellContent(cell, "", ws_anal)
                        return
        pytest.skip("No bare-ITsString Label cell found in Sena 3 discourse charts")