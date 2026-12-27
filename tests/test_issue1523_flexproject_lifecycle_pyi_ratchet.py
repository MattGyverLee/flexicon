#
#   test_issue1523_flexproject_lifecycle_pyi_ratchet.py
#
#   Source ratchet for FLExProject.pyi write-path lifecycle slice (issue #1523).
#
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = REPO / "flexicon" / "code" / "FLExProject.py"
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"

LIFECYCLE_METHODS = frozenset(
    {
        "SetPeerSchemaGuard",
        "HasOpenSessionTask",
        "GetService",
        "GetFactory",
        "Transaction",
        "SaveChanges",
        "RefreshFromDisk",
        "SyncForeignChanges",
        "AbortSession",
        "UndoableOperation",
        "Undo",
        "Redo",
    }
)

LIFECYCLE_PROPERTIES = frozenset(
    {
        "Cache",
        "CurrentDepth",
        "PeerSchemaGuard",
    }
)


def _flex_project_class(tree: ast.AST) -> ast.ClassDef:
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            return node
    raise AssertionError("FLExProject class not found")


def _method_names(cls: ast.ClassDef) -> set[str]:
    return {
        item.name
        for item in cls.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        and not item.name.startswith("_")
    }


def _property_names(cls: ast.ClassDef) -> set[str]:
    names: set[str] = set()
    for item in cls.body:
        if not isinstance(item, ast.FunctionDef):
            continue
        if any(
            isinstance(deco, ast.Name) and deco.id == "property"
            for deco in item.decorator_list
        ):
            names.add(item.name)
    return names


def _close_project_arg_names(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    cls = _flex_project_class(tree)
    for item in cls.body:
        if isinstance(item, ast.FunctionDef) and item.name == "CloseProject":
            return [arg.arg for arg in item.args.args if arg.arg != "self"]
    raise AssertionError(f"CloseProject not found in {path}")


def _open_project_kwonly_defaults(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    cls = _flex_project_class(tree)
    for item in cls.body:
        if isinstance(item, ast.FunctionDef) and item.name == "OpenProject":
            names = [a.arg for a in item.args.args if a.arg != "self"]
            names += [a.arg for a in item.args.kwonlyargs]
            return set(names)
    raise AssertionError(f"OpenProject not found in {path}")


def test_runtime_has_lifecycle_slice():
    runtime_methods = _method_names(_flex_project_class(ast.parse(PY.read_text(encoding="utf-8"), filename=str(PY))))
    missing = LIFECYCLE_METHODS - runtime_methods
    assert not missing, f"runtime FLExProject missing expected methods: {sorted(missing)}"


def test_pyi_declares_lifecycle_methods():
    stub_methods = _method_names(
        _flex_project_class(ast.parse(PYI.read_text(encoding="utf-8"), filename=str(PYI)))
    )
    missing = LIFECYCLE_METHODS - stub_methods
    assert not missing, f"FLExProject.pyi missing lifecycle methods: {sorted(missing)}"


def test_pyi_declares_lifecycle_properties():
    stub_props = _property_names(
        _flex_project_class(ast.parse(PYI.read_text(encoding="utf-8"), filename=str(PYI)))
    )
    missing = LIFECYCLE_PROPERTIES - stub_props
    assert not missing, f"FLExProject.pyi missing lifecycle properties: {sorted(missing)}"


def test_close_project_matches_runtime_no_save_parameter():
    runtime_args = _close_project_arg_names(PY)
    stub_args = _close_project_arg_names(PYI)
    assert runtime_args == stub_args == [], (
        "CloseProject must take only self in runtime and stub; "
        f"runtime={runtime_args!r} stub={stub_args!r}"
    )


def test_open_project_declares_undoable_and_strict_transactions():
    runtime_params = _open_project_kwonly_defaults(PY)
    stub_params = _open_project_kwonly_defaults(PYI)
    for name in ("undoable", "strict_transactions"):
        assert name in runtime_params, f"runtime OpenProject missing {name}"
        assert name in stub_params, f"stub OpenProject missing {name}"