#
#   test_issue1371_custom_field_sttext_offline.py
#
#   Offline ratchet for issue #1371: GetCustomFieldValue OwningAtomic StText.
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
    / "test_issue1371_custom_field_sttext_live.py"
)


def _get_custom_field_value_block(text: str) -> str:
    start = text.index("def GetCustomFieldValue")
    end = text.index("def LexiconFieldIsStringType", start)
    return text[start:end]


def test_issue1371_flexproject_owning_atomic_sttext_branch():
    block = _get_custom_field_value_block(FLEX_PROJECT.read_text(encoding="utf-8"))
    assert "issue #1371" in block
    assert "CellarPropertyType.OwningAtomic" in block
    assert "ParagraphsOS" in block
    assert "not multiparagraph StText" in block


def test_issue1371_customfields_getvalue_documents_sttext():
    text = CUSTOM_FIELD_OPS.read_text(encoding="utf-8")
    start = text.index("def GetValue")
    end = text.index("def SetValue", start)
    block = text[start:end]
    assert "issue #1371" in block
    assert "OwningAtomic multiparagraph" in block


def test_issue1371_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1371"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetValue" in body