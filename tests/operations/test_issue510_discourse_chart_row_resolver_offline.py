#
#   test_issue510_discourse_chart_row_resolver_offline.py
#
#   Offline ratchet for issue #510 chart/row resolver cast alignment.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DISCOURSE = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "DiscourseOperations.py"
CHART_REF = REPO_ROOT / "flexicon" / "code" / "Discourse" / "ConstChartOperations.py"
ROW_REF = REPO_ROOT / "flexicon" / "code" / "Discourse" / "ConstChartRowOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue510_discourse_chart_row_resolver_live.py"
)


def test_issue510_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #510"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "Object(" in body
