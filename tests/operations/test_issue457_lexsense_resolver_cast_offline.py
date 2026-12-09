#
#   test_issue457_lexsense_resolver_cast_offline.py
#
#   Offline ratchet for issue #457 LexSenseOperations HVO resolver casts.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
LEX_SENSE_OPS = REPO_ROOT / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue457_lexsense_resolver_cast_live.py"
)


def test_issue457_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #457"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "Gloss" in text
    assert "isinstance(hvo, int)" in text
    assert "requires_live_project" in text
