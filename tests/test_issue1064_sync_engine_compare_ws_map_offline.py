#
#   test_issue1064_sync_engine_compare_ws_map_offline.py
#
#   Offline regression for issue #1064: SyncEngine must pass ws_map through
#   compare into DiffEngine.compare (AST ratchet; no flexicon import).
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


def _parse_engine() -> ast.Module:
    return ast.parse(ENGINE_PY.read_text(encoding="utf-8"), filename=str(ENGINE_PY))


def _find_method(tree: ast.Module, name: str) -> ast.FunctionDef:
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "SyncEngine":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == name:
                    return item
    raise AssertionError(f"SyncEngine.{name} not found in {ENGINE_PY}")


def _keyword_arg_names(call: ast.Call) -> set[str]:
    return {kw.arg for kw in call.keywords if kw.arg is not None}


class TestIssue1064SyncEngineCompareWsMapOffline:
    """Cloud-safe AST ratchet for #1064 ws_map plumbing."""

    def test_compare_method_accepts_ws_map(self):
        compare_fn = _find_method(_parse_engine(), "compare")
        arg_names = [a.arg for a in compare_fn.args.args]
        assert "ws_map" in arg_names, (
            "SyncEngine.compare must accept ws_map (issue #1064)"
        )

    def test_compare_forwards_ws_map_to_diff_engine(self):
        compare_fn = _find_method(_parse_engine(), "compare")
        forwarded = False
        for node in ast.walk(compare_fn):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "compare":
                if isinstance(func.value, ast.Attribute) and func.value.attr == "diff_engine":
                    if "ws_map" in _keyword_arg_names(node):
                        forwarded = True
        assert forwarded, (
            "SyncEngine.compare must pass ws_map= to self.diff_engine.compare"
        )

    def test_sync_passes_ws_map_into_compare(self):
        sync_fn = _find_method(_parse_engine(), "sync")
        passed = False
        for node in ast.walk(sync_fn):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "compare":
                if isinstance(func.value, ast.Name) and func.value.id == "self":
                    if "ws_map" in _keyword_arg_names(node):
                        passed = True
        assert passed, (
            "SyncEngine.sync must pass ws_map= into self.compare"
        )