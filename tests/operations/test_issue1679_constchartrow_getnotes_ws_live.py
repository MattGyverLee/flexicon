#
#   test_issue1679_constchartrow_getnotes_ws_live.py
#
#   Live verification for issue #1679: ConstChartRowOperations.GetNotes ws.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1679_"


class TestIssue1679ConstChartRowGetNotesWs:
    @pytest.mark.live_phase("ConstChartRowOperations", "write")
    def test_getnotes_respects_explicit_writing_system(self, target_sandbox):
        charts = list(target_sandbox.ConstCharts.GetAll())
        if not charts:
            pytest.skip("Target has no constituency charts for row notes test")
        chart = charts[0]
        row = target_sandbox.ConstChartRows.Create(chart)
        assert row is not None

        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}row_notes"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        original = target_sandbox.ConstChartRows.GetNotes(row, ws_anal)
        try:
            target_sandbox.ConstChartRows.SetNotes(row, marker, ws_anal)
            assert target_sandbox.ConstChartRows.GetNotes(row, ws_anal) == marker
            if other_ws != ws_anal:
                assert target_sandbox.ConstChartRows.GetNotes(row, other_ws) == ""
        finally:
            target_sandbox.ConstChartRows.SetNotes(row, original or "", ws_anal)
            target_sandbox.ConstChartRows.Delete(row)