#
#   test_issue1080_hierarchical_lexeme_remap_offline.py
#
#   Offline regression for issue #1080: lexeme-form import must reset the
#   per-object translation Guid remap bucket before copy_properties (AST ratchet).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
HI_PY = REPO_ROOT / "flexicon" / "sync" / "hierarchical_importer.py"
MERGE_PY = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"


def _parse(path: pathlib.Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _find_method(tree: ast.Module, class_name: str, name: str) -> ast.FunctionDef:
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == name:
                    return item
    raise AssertionError(f"{class_name}.{name} not found")


class TestIssue1080HierarchicalLexemeRemapOffline:
    """Cloud-safe AST ratchet for #1080."""

    def test_merge_ops_exposes_begin_capture_helper(self):
        tree = _parse(MERGE_PY)
        _find_method(tree, "MergeOperations", "begin_per_object_translation_guid_capture")

    def test_lexeme_form_import_calls_begin_capture_before_copy(self):
        import_fn = _find_method(_parse(HI_PY), "HierarchicalImporter", "_import_objects")
        capture_calls = [
            n
            for n in ast.walk(import_fn)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "begin_per_object_translation_guid_capture"
        ]
        copy_calls = [
            n
            for n in ast.walk(import_fn)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "copy_properties"
        ]
        assert capture_calls and copy_calls
        assert min(c.lineno for c in capture_calls) < min(c.lineno for c in copy_calls)