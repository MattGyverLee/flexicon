#
#   test_ratchet_export_parity.py
#
#   Class-wide ratchet R1: every *Operations class is exported from the
#   package root (flexicon/__init__.py + flexicon/__init__.pyi, imports and
#   __all__). Replaces the per-issue export ratchets (one hourly slice per
#   class); a new Operations class that is not exported fails here, in the
#   PR that introduces it, instead of becoming a follow-up slice.
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = REPO_ROOT / "flexicon"
INIT_PY = PACKAGE / "__init__.py"
INIT_PYI = PACKAGE / "__init__.pyi"

# Operations classes intentionally NOT exported from the package root.
# Each entry needs a reason; the stale-allowlist test below fails if an
# entry stops existing or starts being exported, so exemptions cannot rot.
ALLOWLIST = {
    "BaseOperations": "abstract base for Operations classes; internal, "
    "consumers use the concrete subclasses / project accessors",
}


def _operations_classes():
    """Map *Operations class name -> defining module path (AST scan)."""
    found = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        if path.name == "__init__.py" or "tests" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.endswith("Operations"):
                found.setdefault(node.name, []).append(path)
    return found


def _imported_names(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                names.add(alias.asname or alias.name)
    return names


def _all_names(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets
        ):
            return {
                elt.value
                for elt in node.value.elts
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
            }
    return set()


_OPERATIONS = _operations_classes()
_EXPORTED = sorted(set(_OPERATIONS) - set(ALLOWLIST))


def test_operations_class_names_are_unique():
    dupes = {name: paths for name, paths in _OPERATIONS.items() if len(paths) > 1}
    assert not dupes, (
        "duplicate *Operations class names make package-root export "
        f"ambiguous: {dupes}"
    )


@pytest.mark.parametrize("name", _EXPORTED)
def test_operations_class_is_exported(name):
    fix = (
        f"add {name} to flexicon/__init__.py and flexicon/__init__.pyi "
        "(import + __all__), or allowlist it in "
        "tests/test_ratchet_export_parity.py with a reason"
    )
    assert name in _imported_names(INIT_PY), f"{name} not imported in __init__.py: {fix}"
    assert name in _imported_names(INIT_PYI), f"{name} not imported in __init__.pyi: {fix}"
    assert name in _all_names(INIT_PY), f"{name} missing from __init__.py __all__: {fix}"
    assert name in _all_names(INIT_PYI), f"{name} missing from __init__.pyi __all__: {fix}"


@pytest.mark.parametrize("name", sorted(ALLOWLIST))
def test_allowlist_entry_is_not_stale(name):
    assert ALLOWLIST[name].strip(), f"allowlist entry {name} needs a reason"
    assert name in _OPERATIONS, (
        f"allowlisted {name} no longer exists; remove it from ALLOWLIST in "
        "tests/test_ratchet_export_parity.py"
    )
    assert name not in _imported_names(INIT_PY), (
        f"allowlisted {name} is now exported from __init__.py; remove it "
        "from ALLOWLIST in tests/test_ratchet_export_parity.py"
    )
