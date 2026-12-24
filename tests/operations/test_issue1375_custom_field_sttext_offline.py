#
#   test_issue1375_custom_field_sttext_offline.py
#
#   Offline ratchet for issue #1375: SetValue OwningAtomic StText custom fields.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FLEX_PROJECT = REPO_ROOT / "flexicon" / "code" / "FLExProject.py"
CUSTOM_FIELD_OPS = (
    REPO_ROOT / "flexicon" / "code" / "System" / "CustomFieldOperations.py"
)
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1375_custom_field_sttext_live.py"
)


def _flexproject_block(text: str, start_name: str, end_name: str) -> str:
    start = text.index(f"def {start_name}")
    end = text.index(f"def {end_name}", start)
    return text[start:end]


def test_issue1375_lexicon_set_multiparagraph_sttext_method():
    text = FLEX_PROJECT.read_text(encoding="utf-8")
    block = _flexproject_block(
        text, "LexiconSetFieldMultiparagraphStText", "LexiconFieldIsStringType"
    )
    assert "issue #1375" in block
    assert "CellarPropertyType.OwningAtomic" in block
    assert "IStTextFactory" in block
    assert "IStTxtParaFactory" in block
    assert "not multiparagraph StText" in block


def test_issue1375_customfields_setvalue_owning_atomic_branch():
    text = CUSTOM_FIELD_OPS.read_text(encoding="utf-8")
    block = _flexproject_block(text, "SetValue", "ClearValue")
    assert "issue #1375" in block
    assert "CellarPropertyType.OwningAtomic" in block
    assert "LexiconSetFieldMultiparagraphStText" in block


def test_issue1375_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1375"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "SetValue" in body