#
#   test_issue1274_1275_custom_field_matrix_offline.py
#
#   Offline ratchet for issues #1274/#1275: the custom-field type x verb
#   matrix. Each field type in _CUSTOM_FIELD_TYPE_SPECS must be covered by
#   every verb (create, shape, get, set, clear); adding a type row without
#   wiring a verb fails here, per row -- no census/count assertions, the
#   table is expected to grow.
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
CUSTOM_FIELD_OPS = (
    REPO_ROOT / "flexicon" / "code" / "System" / "CustomFieldOperations.py"
)
FLEX_PROJECT = REPO_ROOT / "flexicon" / "code" / "FLExProject.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1274_1275_custom_field_create_live.py"
)

# Per-type verb coverage: the source markers that prove each verb handles
# the type. String-family types are handled through the Cellar*Types sets
# rather than by name, so their markers name the set.
_MATRIX = {
    "String": {
        "get": "CellarStringTypes",
        "set": "CellarAllStringTypes",
        "clear": "LexiconClearField",
    },
    "MultiString": {
        "get": "CellarMultiStringTypes",
        "set": "CellarAllStringTypes",
        "clear": "CellarMultiStringTypes",
    },
    "MultiUnicode": {
        "get": "CellarMultiStringTypes",
        "set": "CellarAllStringTypes",
        "clear": "CellarMultiStringTypes",
    },
    "Integer": {
        "get": "CellarPropertyType.Integer",
        "set": "CellarPropertyType.Integer",
        "clear": "CellarPropertyType.Integer",
    },
    "GenDate": {
        "get": "CellarPropertyType.GenDate",
        "set": "CellarPropertyType.GenDate",
        "clear": "CellarPropertyType.GenDate",
    },
    "ReferenceAtom": {
        "get": "CellarPropertyType.ReferenceAtom",
        "set": "CellarPropertyType.ReferenceAtom",
        "clear": "CellarPropertyType.ReferenceAtom",
    },
    "ReferenceCollection": {
        "get": "CellarPropertyType.ReferenceCollection",
        "set": "CellarPropertyType.ReferenceCollection",
        "clear": "CellarPropertyType.ReferenceCollection",
    },
    "OwningAtomic": {
        "get": "CellarPropertyType.OwningAtomic",
        "set": "CellarPropertyType.OwningAtomic",
        "clear": "CellarPropertyType.OwningAtomic",
    },
}


def _spec_table_keys():
    tree = ast.parse(CUSTOM_FIELD_OPS.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "_CUSTOM_FIELD_TYPE_SPECS"
            for t in node.targets
        ):
            return {
                key.value
                for key in node.value.keys
                if isinstance(key, ast.Constant)
            }
    raise AssertionError("_CUSTOM_FIELD_TYPE_SPECS table not found")


def _block(text, start_name, end_name):
    start = text.index(f"def {start_name}")
    end = text.index(f"def {end_name}", start)
    return text[start:end]


def test_matrix_rows_match_spec_table():
    """Every creatable type has a matrix row, and vice versa."""
    assert _spec_table_keys() == set(_MATRIX)


@pytest.mark.parametrize("field_type", sorted(_MATRIX))
def test_each_type_covered_by_each_verb(field_type):
    ops = CUSTOM_FIELD_OPS.read_text(encoding="utf-8")
    project = FLEX_PROJECT.read_text(encoding="utf-8")
    markers = _MATRIX[field_type]

    # Create: driven by the spec table, through the FieldDescription
    # schema path in its own non-undoable unit of work -- never raw
    # AddCustomField, which skips RegisterObjectAsModified (issue #21).
    create = _block(ops, "CreateField", "DeleteField")
    assert "_CUSTOM_FIELD_TYPE_SPECS" in create
    assert "FieldDescription" in create
    assert "NonUndoableUnitOfWorkHelper.Do" in create
    assert "mdc.AddCustomField" not in create
    assert "destination_class" in create
    assert "list_root" in create

    # Shape: destination class + list-root Guid readable for replication.
    shape = _block(ops, "GetFieldShape", "SetFieldName")
    assert "GetDstClsId" in shape
    assert "GetFieldListRoot" in shape
    assert "listRootId" in shape
    # The list root is a Guid; int()-converting it was the #1369 defect.
    assert "int(mdc.GetFieldListRoot" not in shape

    # Get / Set / Clear each branch on this type.
    get = _block(project, "GetCustomFieldValue", "LexiconSetFieldMultiparagraphStText")
    assert markers["get"] in get, f"GetCustomFieldValue misses {field_type}"
    set_block = _block(ops, "SetValue", "ClearValue")
    assert markers["set"] in set_block, f"SetValue misses {field_type}"
    clear = _block(ops, "ClearValue", "GetListValues")
    assert markers["clear"] in clear, f"ClearValue misses {field_type}"


def test_clear_paths_do_not_route_list_fields_into_string_helper():
    """Empty-list clears must not call the string-only LexiconClearField."""
    ops = CUSTOM_FIELD_OPS.read_text(encoding="utf-8")
    for start, end in (("RemoveListValue", "GetOwnerClass"),
                       ("SetListFieldMultiple", "_FindFieldForObject")):
        block = _block(ops, start, end)
        assert "_ClearReferenceCollection" in block
        assert "LexiconClearField" not in block


def test_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1274/#1275"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "CreateField" in body
    assert "target_sandbox_undoable" in body
