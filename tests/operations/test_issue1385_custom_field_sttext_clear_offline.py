#
#   test_issue1385_custom_field_sttext_clear_offline.py
#
#   Offline ratchet for issue #1385: ClearValue OwningAtomic StText custom fields.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
CUSTOM_FIELD_OPS = (
    REPO_ROOT / "flexicon" / "code" / "System" / "CustomFieldOperations.py"
)
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1385_custom_field_sttext_clear_live.py"
)


def _clear_value_block(text: str) -> str:
    start = text.index("def ClearValue")
    end = text.index("def GetListValues", start)
    return text[start:end]


def test_issue1385_clearvalue_owning_atomic_branch():
    block = _clear_value_block(CUSTOM_FIELD_OPS.read_text(encoding="utf-8"))
    assert "issue #1385" in block
    assert "CellarPropertyType.OwningAtomic" in block
    assert "LexiconSetFieldMultiparagraphStText" in block
    assert "[], ws_handle" in block


def test_issue1385_clearvalue_returns_before_lexicon_clear_field():
    block = _clear_value_block(CUSTOM_FIELD_OPS.read_text(encoding="utf-8"))
    owning = block.index("CellarPropertyType.OwningAtomic")
    lex_clear = block.index("LexiconClearField", owning)
    assert block.index("return", owning) < lex_clear


def test_issue1385_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1385"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "ClearValue" in body