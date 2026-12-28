#
#   test_ratchet_flexproject_stub_parity.py
#
#   Class-wide ratchet R3: every public FLExProject member appears in
#   flexicon/code/FLExProject.pyi with a return annotation, every stub
#   function exists at runtime (no phantoms), and Operations accessor
#   properties are typed as the Operations class they instantiate.
#   Replaces the per-accessor *_pyi_ratchet slices; the legacy Lexicon*/Get*
#   surface was bulk-stubbed (Any types) to exhaust the class.
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = REPO_ROOT / "flexicon" / "code" / "FLExProject.py"
PYI = REPO_ROOT / "flexicon" / "code" / "FLExProject.pyi"

# Private FLExProject members intentionally absent from the stub.
# Each entry needs a reason; the stale-allowlist test below fails if an
# entry stops existing, stops being private, or gets stubbed.
PRIVATE_ALLOWLIST = {
    "_ReadActionHandlerDepth": "private session-state helper",
    "_TransactionCM": "private transaction context-manager helper",
    "_ValidateDonor": "private FromOpenProject donor validation",
    "__FindCustomField": "name-mangled private custom-field helper",
    "__GetCustomFieldsOfType": "name-mangled private custom-field helper",
    "__NormaliseLangTag": "name-mangled private writing-system helper",
    "__ValidatedHvo": "name-mangled private validation helper",
    "__WSHandle": "name-mangled private writing-system helper",
    "__WSHandleAnalysis": "name-mangled private writing-system helper",
    "__WSHandleVernacular": "name-mangled private writing-system helper",
}


def _flexproject_class(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "FLExProject":
            return node
    raise AssertionError(f"FLExProject class not found in {path}")


def _members(path):
    """name -> FunctionDef or AnnAssign node, for FLExProject class body."""
    out = {}
    for item in _flexproject_class(path).body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[item.name] = item
        elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            out[item.target.id] = item
    return out


_RUNTIME = _members(PY)
_STUB = _members(PYI)
_PUBLIC = sorted(name for name in _RUNTIME if not name.startswith("_"))
_STUB_FUNCTIONS = sorted(
    name for name, node in _STUB.items() if isinstance(node, ast.FunctionDef)
)


def _is_property(node):
    return isinstance(node, ast.FunctionDef) and any(
        ast.unparse(d) == "property" for d in node.decorator_list
    )


def _accessor_operations_type(name, _seen=None):
    """Operations class a FLExProject property instantiates, or None.

    Derived from the runtime body: a lazy ``from .X import YOperations``
    (possibly aliased) followed by ``YOperations(self)``, or an alias
    property returning ``self.<OtherAccessor>`` (resolved recursively).
    """
    _seen = _seen or set()
    if name in _seen or name not in _RUNTIME:
        return None
    _seen.add(name)
    node = _RUNTIME[name]
    if not _is_property(node):
        return None
    aliases = {}
    for sub in ast.walk(node):
        if isinstance(sub, ast.ImportFrom):
            for alias in sub.names:
                if alias.name.endswith("Operations"):
                    aliases[alias.asname or alias.name] = alias.name
    for sub in ast.walk(node):
        if (
            isinstance(sub, ast.Call)
            and isinstance(sub.func, ast.Name)
            and sub.func.id in aliases
        ):
            return aliases[sub.func.id]
    for sub in ast.walk(node):
        if (
            isinstance(sub, ast.Return)
            and isinstance(sub.value, ast.Attribute)
            and isinstance(sub.value.value, ast.Name)
            and sub.value.value.id == "self"
        ):
            return _accessor_operations_type(sub.value.attr, _seen)
    return None


_ACCESSORS = [
    name for name in _PUBLIC if _accessor_operations_type(name) is not None
]


@pytest.mark.parametrize("name", _PUBLIC)
def test_public_member_is_stubbed(name):
    assert name in _STUB, (
        f"FLExProject.{name} is public at runtime but absent from "
        "flexicon/code/FLExProject.pyi; add a stub entry (Any types are "
        "acceptable until individually tightened)"
    )
    stub_node = _STUB[name]
    if isinstance(stub_node, ast.FunctionDef):
        assert stub_node.returns is not None, (
            f"FLExProject.pyi entry for {name} has no return annotation; "
            "annotate it (Any if the type is not yet known)"
        )


@pytest.mark.parametrize("name", _STUB_FUNCTIONS)
def test_stub_function_exists_at_runtime(name):
    assert name in _RUNTIME, (
        f"FLExProject.pyi declares {name} but the runtime class has no "
        "such member; remove the phantom stub entry or implement it"
    )


@pytest.mark.parametrize("name", _ACCESSORS)
def test_accessor_return_type_matches_instantiated_operations(name):
    expected = _accessor_operations_type(name)
    stub_node = _STUB.get(name)
    actual = (
        ast.unparse(stub_node.returns)
        if isinstance(stub_node, ast.FunctionDef) and stub_node.returns
        else None
    )
    assert actual == expected, (
        f"FLExProject.{name} instantiates {expected} at runtime but "
        f"FLExProject.pyi types it as {actual!r}; fix the stub return type"
    )


@pytest.mark.parametrize("name", sorted(PRIVATE_ALLOWLIST))
def test_private_allowlist_entry_is_not_stale(name):
    assert PRIVATE_ALLOWLIST[name].strip(), f"allowlist entry {name} needs a reason"
    assert name in _RUNTIME, (
        f"allowlisted {name} no longer exists on FLExProject; remove it "
        "from PRIVATE_ALLOWLIST in tests/test_ratchet_flexproject_stub_parity.py"
    )
    assert name.startswith("_"), (
        f"allowlisted {name} is no longer private; stub it in "
        "FLExProject.pyi and remove it from PRIVATE_ALLOWLIST"
    )
    assert name not in _STUB, (
        f"allowlisted {name} is now stubbed in FLExProject.pyi; remove it "
        "from PRIVATE_ALLOWLIST in tests/test_ratchet_flexproject_stub_parity.py"
    )


def test_private_members_are_allowlisted():
    unlisted = sorted(
        name
        for name in _RUNTIME
        if name.startswith("_") and name not in PRIVATE_ALLOWLIST and name not in _STUB
    )
    assert not unlisted, (
        f"private FLExProject members {unlisted} are neither stubbed nor "
        "allowlisted; stub them or add them to PRIVATE_ALLOWLIST in "
        "tests/test_ratchet_flexproject_stub_parity.py with a reason"
    )
