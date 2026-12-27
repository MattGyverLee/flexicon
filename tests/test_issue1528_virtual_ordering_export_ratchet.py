#
#   test_issue1528_virtual_ordering_export_ratchet.py
#
#   Offline ratchet for VirtualOrderingOperations top-level export (issue #1528).
#
#   Copyright 2026
#

import ast
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
INIT_PY = REPO_ROOT / "flexicon" / "__init__.py"
INIT_PYI = REPO_ROOT / "flexicon" / "__init__.pyi"

EXPORT_NAME = "VirtualOrderingOperations"


def _parse(path: pathlib.Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _all_literal_names(tree: ast.Module) -> set[str]:
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "__all__":
                value = node.value
                if isinstance(value, (ast.List, ast.Tuple)):
                    names = set()
                    for elt in value.elts:
                        if isinstance(elt, ast.Constant) and isinstance(
                            elt.value, str
                        ):
                            names.add(elt.value)
                    return names
    return set()


def _runtime_imports_name(tree: ast.Module, public_name: str) -> bool:
    for node in tree.body:
        if not isinstance(node, ast.ImportFrom):
            continue
        for alias in node.names:
            bound = alias.asname or alias.name
            if bound == public_name:
                return True
    return False


def test_virtual_ordering_operations_is_in_runtime_all():
    missing = {EXPORT_NAME} - _all_literal_names(_parse(INIT_PY))
    assert not missing, (
        f"flexicon/__init__.py __all__ must list {EXPORT_NAME!r} "
        f"(from flexicon import {EXPORT_NAME})"
    )


def test_virtual_ordering_operations_has_eager_import_binding():
    assert _runtime_imports_name(_parse(INIT_PY), EXPORT_NAME), (
        f"flexicon/__init__.py must import {EXPORT_NAME} at module level"
    )


def test_stub_all_lists_virtual_ordering_operations():
    missing = {EXPORT_NAME} - _all_literal_names(_parse(INIT_PYI))
    assert not missing, (
        f"flexicon/__init__.pyi __all__ must list {EXPORT_NAME!r}"
    )