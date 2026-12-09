#
#   test_issue449_wrapper_unwrap_offline.py
#
#   Offline ratchet for issue #449 (no FieldWorks / libmono required).
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def test_issue449_live_gate_module_exists():
    live = REPO_ROOT / "tests" / "operations" / "test_issue449_getall_roundtrip_live.py"
    assert live.is_file()
    text = live.read_text(encoding="utf-8")
    assert "GetForm(item)" in text
    assert "GetSyncableProperties" in text
    assert "requires_live_project" in text
