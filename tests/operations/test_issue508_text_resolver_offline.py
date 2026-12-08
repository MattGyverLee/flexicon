#
#   test_issue508_text_resolver_offline.py
#
#   Offline ratchet for issue #508 text __GetTextObject cast alignment.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PARAGRAPH = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "ParagraphOperations.py"
DISCOURSE = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "DiscourseOperations.py"
TEXT_REF = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "TextOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue508_text_resolver_live.py"
)


def test_issue508_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #508"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "Object(" in body
