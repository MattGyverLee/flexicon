#
#   test_issue1677_constchartrow_getlabel_ws_live.py
#
#   Live verification for issue #1677: ConstChartRowOperations.GetLabel ws.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1677_"


class TestIssue1677ConstChartRowGetLabelWs:
    @pytest.mark.live_phase("ConstChartRowOperations", "write")
    def test_getlabel_respects_explicit_writing_system(self, target_sandbox):
        charts = list(target_sandbox.ConstCharts.GetAll())
        if not charts:
            pytest.skip("Target has no constituency charts for row label test")
        chart = charts[0]
        row = target_sandbox.ConstChartRows.Create(chart)
        assert row is not None

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}row_label"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        original = target_sandbox.ConstChartRows.GetLabel(row, ws_anal)
        try:
            target_sandbox.ConstChartRows.SetLabel(row, marker, ws_anal)
            assert target_sandbox.ConstChartRows.GetLabel(row, ws_anal) == marker
            if other_ws != ws_anal:
                assert target_sandbox.ConstChartRows.GetLabel(row, other_ws) == ""
        finally:
            target_sandbox.ConstChartRows.SetLabel(row, original or "", ws_anal)
            target_sandbox.ConstChartRows.Delete(row)