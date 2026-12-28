#
#   test_ratchet_stub_parity.py
#
#   Class-wide ratchet R2: every module defining an *Operations class has a
#   sibling .pyi stub, the class is present in the stub, and the stub's
#   public method set equals the runtime public method set (no missing
#   methods, no phantom names). Replaces the per-issue *_pyi_ratchet tests
#   (one hourly slice per class).
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = REPO_ROOT / "flexicon"

# Stub classes allowed to declare __getattr__ even though the runtime class
# does not define one. Each entry needs a reason; the stale-allowlist test
# below fails if an entry stops applying.
GETATTR_ALLOWLIST = {
    "ParserOperations": "hand-written closed-surface stub deliberately "
    "declares __getattr__ -> Any (see ParserOperations.pyi header)",
}


def _class_public_methods(path, class_name):
    """Public method names of class_name in path, or None if class absent."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            }
    return None


def _class_all_methods(path, class_name):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
    return None


def _operations_rows():
    """(module path, class name) for every *Operations class (AST scan)."""
    rows = []
    for path in sorted(PACKAGE.rglob("*.py")):
        if path.name == "__init__.py" or "tests" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.endswith("Operations"):
                rows.append((path, node.name))
    return rows


_ROWS = _operations_rows()


@pytest.mark.parametrize(
    "module,class_name",
    _ROWS,
    ids=[f"{p.relative_to(REPO_ROOT)}:{c}" for p, c in _ROWS],
)
def test_operations_stub_parity(module, class_name):
    stub = module.with_suffix(".pyi")
    rel = module.relative_to(REPO_ROOT)
    assert stub.exists(), (
        f"{rel} defines {class_name} but has no sibling stub; create "
        f"{stub.relative_to(REPO_ROOT)} covering its public methods"
    )
    runtime = _class_public_methods(module, class_name)
    stubbed = _class_public_methods(stub, class_name)
    assert stubbed is not None, (
        f"{stub.relative_to(REPO_ROOT)} does not declare {class_name}; "
        "add the class with its public methods"
    )
    missing = sorted(runtime - stubbed)
    phantom = sorted(stubbed - runtime)
    assert not missing and not phantom, (
        f"{class_name} stub/runtime public methods differ: "
        f"missing from stub {missing}, phantom in stub {phantom}; "
        f"align {stub.relative_to(REPO_ROOT)} with {rel}"
    )
    if class_name not in GETATTR_ALLOWLIST:
        assert "__getattr__" not in _class_all_methods(stub, class_name), (
            f"{class_name} stub declares catch-all __getattr__, which hides "
            "missing-method drift; remove it or allowlist it in "
            "tests/test_ratchet_stub_parity.py with a reason"
        )


@pytest.mark.parametrize("class_name", sorted(GETATTR_ALLOWLIST))
def test_getattr_allowlist_entry_is_not_stale(class_name):
    assert GETATTR_ALLOWLIST[class_name].strip(), (
        f"allowlist entry {class_name} needs a reason"
    )
    rows = [(m, c) for m, c in _ROWS if c == class_name]
    assert rows, (
        f"allowlisted {class_name} no longer exists; remove it from "
        "GETATTR_ALLOWLIST in tests/test_ratchet_stub_parity.py"
    )
    module, _ = rows[0]
    stub_methods = _class_all_methods(module.with_suffix(".pyi"), class_name)
    assert stub_methods is not None and "__getattr__" in stub_methods, (
        f"allowlisted {class_name} stub no longer declares __getattr__; "
        "remove it from GETATTR_ALLOWLIST in tests/test_ratchet_stub_parity.py"
    )
