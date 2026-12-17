#
#   test_issue1071_sync_create_translation_guid_offline.py
#
#   Offline regression for issue #1071: sync create SyncChange details and
#   create_object remap bucket reset (AST ratchet; no flexicon import).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE_PY = REPO_ROOT / "flexicon" / "sync" / "engine.py"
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


def _keyword_arg_names(call: ast.Call) -> set[str]:
    return {kw.arg for kw in call.keywords if kw.arg is not None}


class TestIssue1071SyncCreateTranslationGuidOffline:
    """Cloud-safe AST ratchet for #1071."""

    def test_sync_create_records_translation_guid_details(self):
        sync_fn = _find_method(_parse(ENGINE_PY), "SyncEngine", "sync")
        sync_src = ast.get_source_segment(
            ENGINE_PY.read_text(encoding="utf-8"), sync_fn
        ) or ""
        assert "GetLastUpdateTranslationGuidReplacements" in sync_src
        assert '"translation_guid_replacements"' in sync_src
        assert "operation=\"create\"" in sync_src or "operation='create'" in sync_src

    def test_create_object_resets_last_update_bucket_before_copy(self):
        create_fn = _find_method(_parse(MERGE_PY), "MergeOperations", "create_object")
        body = ast.dump(create_fn)
        assert "_last_update_translation_guid_replacements" in body
        assert "_discard_ops_translation_guid_replacements" in body
        copy_calls = [
            n
            for n in ast.walk(create_fn)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "copy_properties"
        ]
        assert copy_calls, "create_object must call copy_properties"
        # Reset assignments must appear before the first copy_properties call
        first_copy_lineno = min(c.lineno for c in copy_calls)
        resets = [
            n
            for n in ast.walk(create_fn)
            if isinstance(n, ast.Assign)
            and any(
                isinstance(t, ast.Attribute)
                and t.attr == "_last_update_translation_guid_replacements"
                for t in n.targets
            )
        ]
        assert resets and min(r.lineno for r in resets) < first_copy_lineno