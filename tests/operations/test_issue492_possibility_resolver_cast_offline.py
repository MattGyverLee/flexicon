#
#   test_issue492_possibility_resolver_cast_offline.py
#
#   Offline ratchet for issue #492 PossibilityListOperations HVO resolver casts.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
POSS_OPS = REPO_ROOT / "flexicon" / "code" / "Lists" / "PossibilityListOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue492_possibility_resolver_cast_live.py"
)


def test_issue492_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #492"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "GetItemName" in text
    assert "GetListName" in text
    assert "isinstance(hvo, int)" in text
    assert "requires_live_project" in text
