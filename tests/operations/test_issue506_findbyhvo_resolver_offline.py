#
#   test_issue506_findbyhvo_resolver_offline.py
#
#   Offline ratchet for issue #506 FindByHvo HVO resolution.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue506_findbyhvo_resolver_live.py"
)


def test_issue506_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #506"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "FindByHvo" in text
    assert "requires_live_project" in text
