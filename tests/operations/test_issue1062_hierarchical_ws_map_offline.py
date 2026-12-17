#
#   test_issue1062_hierarchical_ws_map_offline.py
#
#   Issues #929 / #1062: HierarchicalImporter accepts ws_map and forwards it
#   to MergeOperations; hierarchical import demos document ws_map.
#
#   Platform: Python 3
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
IMPORTER = REPO / "flexicon" / "sync" / "hierarchical_importer.py"
DEMOS = (
    REPO / "examples" / "hierarchical_import_demo.py",
    REPO / "examples" / "sync_hierarchical_demo.py",
)


def _func_param_names(class_name: str, func_name: str) -> list[str]:
    tree = ast.parse(IMPORTER.read_text(encoding="utf-8"), filename=str(IMPORTER))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == func_name:
                    return [a.arg for a in item.args.args]
    raise AssertionError(f"{class_name}.{func_name} not found")


def _import_objects_forwards_ws_map() -> bool:
    tree = ast.parse(IMPORTER.read_text(encoding="utf-8"), filename=str(IMPORTER))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "HierarchicalImporter":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == "_import_objects":
                    for child in ast.walk(item):
                        if not isinstance(child, ast.Call):
                            continue
                        func = child.func
                        if not isinstance(func, ast.Attribute):
                            continue
                        if func.attr not in ("create_object", "copy_properties"):
                            continue
                        for kw in child.keywords:
                            if kw.arg == "ws_map":
                                return True
    return False


class TestIssue1062HierarchicalWsMapRatchet:
    def test_public_import_methods_accept_ws_map(self):
        for method in ("import_with_dependencies", "import_related"):
            params = _func_param_names("HierarchicalImporter", method)
            assert "ws_map" in params, f"{method} must accept ws_map (#929)"

    def test_import_objects_passes_ws_map_to_merger(self):
        assert _import_objects_forwards_ws_map(), (
            "_import_objects must pass ws_map= into create_object / copy_properties"
        )

    def test_hierarchical_demos_mention_ws_map(self):
        for path in DEMOS:
            text = path.read_text(encoding="utf-8")
            assert "ws_map" in text, f"{path.name} must document ws_map (#1062)"