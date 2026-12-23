#
#   test_issue1369_custom_field_shape_offline.py
#
#   Offline ratchet for issue #1369 CustomFieldOperations.GetFieldShape.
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
    / "test_issue1369_custom_field_shape_live.py"
)


def _get_field_shape_block(text: str) -> str:
    start = text.index("def GetFieldShape")
    end = text.index("def SetFieldName", start)
    return text[start:end]


def test_issue1369_get_field_shape_uses_mdc_helpers():
    block = _get_field_shape_block(CUSTOM_FIELD_OPS.read_text(encoding="utf-8"))
    assert "issue #1369" in block
    assert "GetFieldWs" in block
    assert "GetFieldListRoot" in block
    assert "GetDstClsId" in block
    assert "GetDstClsName" in block
    assert "listRootClassId" in block
    assert "destinationClassId" in block


def test_issue1369_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1369"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetFieldShape" in body