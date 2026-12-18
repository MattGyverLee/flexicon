#
#   test_issue1076_merge_update_compareto_ws_map_offline.py
#
#   Offline regression for issue #1076: MergeOperations.update_object must
#   honour ws_map on the CompareTo gate (AST ratchet; no flexicon import).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MERGE_PY = REPO_ROOT / "flexicon" / "sync" / "merge_ops.py"
COMPARE_PY = REPO_ROOT / "flexicon" / "code" / "Shared" / "compare_to.py"


def _parse(path: pathlib.Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _find_method(tree: ast.Module, class_name: str, name: str) -> ast.FunctionDef:
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == name:
                    return item
    raise AssertionError(f"{class_name}.{name} not found")


class TestIssue1076MergeUpdateCompareToWsMapOffline(unittest.TestCase):
    """Cloud-safe AST ratchet for #1076."""

    def test_compare_to_helper_module_exports_ws_map_filter(self):
        tree = _parse(COMPARE_PY)
        names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert "apply_ws_map_to_compareto_differences" in names

    def test_update_object_applies_ws_map_after_compareto(self):
        update_fn = _find_method(_parse(MERGE_PY), "MergeOperations", "update_object")
        src = ast.get_source_segment(MERGE_PY.read_text(encoding="utf-8"), update_fn) or ""
        assert "apply_ws_map_to_compareto_differences" in src
        assert "is_different = bool(differences)" in src