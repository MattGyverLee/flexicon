#
#   test_ratchet_docs_surface_parity.py
#
#   Cross-surface docs ratchet for the segment-note write API (#1278)
#   and the custom-field shape API (#1369/#1274): the same API is
#   documented in FUNCTION_REFERENCE.md, MIGRATION_GUIDE.md, and
#   API_ISSUES_CATEGORIZED.md, and the hourly slices that added those
#   sections (#1549/#1553/#1555/#1557) each fenced only their own file
#   with hand-copied strings -- one of them (#1549) was already stale
#   on arrival, fencing the pre-#1551 ``listRootClassId`` key that no
#   longer exists. Rows here derive the expected signature / shape
#   keys from the source AST, so a rename in code fails the docs rows
#   in the same PR instead of becoming a follow-up docs slice.
#
#   Scope is deliberately these two APIs. Per-method completeness
#   inside pre-existing FUNCTION_REFERENCE sections (~382 public
#   method names absent, per the #1547 audit) is NOT fenced here; it
#   needs a backfill before a fence can pass.
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = REPO_ROOT / "docs"
SEGMENT_OPS = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "SegmentOperations.py"
CUSTOM_FIELD_OPS = (
    REPO_ROOT / "flexicon" / "code" / "System" / "CustomFieldOperations.py"
)


def _method_params(path, class_name, method_name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == method_name:
                    return [a.arg for a in item.args.args if a.arg != "self"]
    raise AssertionError(f"{class_name}.{method_name} not found in {path}")


def _returned_dict_keys(path, class_name, method_name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == method_name:
                    for sub in ast.walk(item):
                        if isinstance(sub, ast.Return) and isinstance(
                            sub.value, ast.Dict
                        ):
                            return [
                                k.value
                                for k in sub.value.keys
                                if isinstance(k, ast.Constant)
                            ]
    raise AssertionError(f"{class_name}.{method_name} returns no dict literal")


def _signature(accessor, method, params):
    rendered = ", ".join(
        p if p in ("segment_or_hvo", "text") else f"{p}=None" for p in params
    )
    return f"project.{accessor}.{method}({rendered})"


# Each row: (doc file, tokens that must appear, tokens that must not).
# Required tokens are built from source where a signature/key is at
# stake; forbidden tokens are the stale claims this ratchet replaces.
def _rows():
    add_note = _signature(
        "Segments",
        "AddNote",
        _method_params(SEGMENT_OPS, "SegmentOperations", "AddNote"),
    )
    create_note = _signature(
        "Segments",
        "CreateNote",
        _method_params(SEGMENT_OPS, "SegmentOperations", "CreateNote"),
    )
    shape_keys = _returned_dict_keys(
        CUSTOM_FIELD_OPS, "CustomFieldOperations", "GetFieldShape"
    )
    assert "listRootId" in shape_keys  # guard: derivation found the real dict
    return [
        (
            "FUNCTION_REFERENCE.md",
            [add_note, create_note, "project.Segments.GetNotes(segment_or_hvo)"],
            ["no write helper in 4.14.0"],
        ),
        (
            "MIGRATION_GUIDE.md",
            [
                add_note,
                "project.Segments.CreateNote",
                "project.CustomFields.GetFieldShape",
                'shape["listRootId"]',
                'shape["destinationClassId"]',
                "destination_class=",
                "list_root=",
            ],
            ["listRootClassId", "remains #1274"],
        ),
        (
            "API_ISSUES_CATEGORIZED.md",
            ["GetNotes", "AddNote", "CreateNote", "NotesOS", "ICmBaseAnnotation"],
            ["No flexicon helper (pre-4.14.0)"],
        ),
    ]


@pytest.mark.parametrize(
    "doc_name,required,forbidden", _rows(), ids=[r[0] for r in _rows()]
)
def test_docs_surface_matches_current_api(doc_name, required, forbidden):
    text = (DOCS / doc_name).read_text(encoding="utf-8")
    for token in required:
        assert token in text, f"{doc_name} missing current-API token {token!r}"
    for token in forbidden:
        assert token not in text, f"{doc_name} still carries stale claim {token!r}"


def test_getfieldshape_keys_documented_in_migration_guide():
    # Every key GetFieldShape returns is named in the migration guide,
    # so a new shape key cannot ship undocumented on this surface.
    text = (DOCS / "MIGRATION_GUIDE.md").read_text(encoding="utf-8")
    keys = _returned_dict_keys(
        CUSTOM_FIELD_OPS, "CustomFieldOperations", "GetFieldShape"
    )
    missing = [k for k in keys if k not in text]
    assert not missing, f"GetFieldShape keys undocumented in MIGRATION_GUIDE: {missing}"
