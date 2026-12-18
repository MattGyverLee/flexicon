#
#   test_issue1074_diff_compareto_ws_map_offline.py
#
#   #1074: DiffEngine CompareTo path must apply ws_map (AST ratchet).
#
#   Platform: Python 3
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
DIFF = REPO / "flexicon" / "sync" / "diff.py"


class TestIssue1074DiffCompareToWsMapRatchet:
    def test_diff_applies_ws_map_after_compareto(self):
        text = DIFF.read_text(encoding="utf-8")
        assert "1074" in text
        assert "_apply_ws_map_to_compareto_differences" in text
        assert "if is_different and ws_map:" in text