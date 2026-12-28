#
#   test_ratchet_function_reference_parity.py
#
#   Class-wide ratchet R4: every *Operations class has a catalog section
#   (### <Name>Operations) in docs/FUNCTION_REFERENCE.md, the section names
#   the class's real FLExProject accessor, and every catalog row
#   (#### `project.<Accessor>.<Method>(...)`) names an accessor that exists
#   and a method that exists on that accessor's class (inherited included).
#   Replaces the per-issue FUNCTION_REFERENCE catalog slices (one hourly
#   slice per missing class, e.g. #1543/#1545); a new Operations class
#   without a catalog section fails here, in the PR that introduces it,
#   instead of becoming a follow-up documentation slice. A stale row --
#   wrong accessor spelling or a method that was never implemented --
#   fails the same way.
#
#   Copyright 2026
#

import ast
import pathlib
import re

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = REPO_ROOT / "flexicon"
REFERENCE = REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"
FLEXPROJECT = PACKAGE / "code" / "FLExProject.py"

# Operations classes intentionally WITHOUT a catalog section. Each entry
# needs a reason; the stale-allowlist test below fails if an entry stops
# existing or gains a section, so exemptions cannot rot.
ALLOWLIST = {
    "BaseOperations": "abstract base for Operations classes; internal, "
    "its inherited reordering helpers are noted in the catalog's "
    "Recent Additions introduction instead of a section of its own",
}

# Catalog headings that intentionally have no matching class. Same
# stale-check discipline as ALLOWLIST.
HEADING_ALLOWLIST = {
    "PictureOperations": "pointer section: sense pictures are managed via "
    "LexSenseOperations, there is no PictureOperations class",
}


def _classes():
    """Map class name -> (base names, public method names) for the package."""
    found = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        if path.name == "__init__.py" or "tests" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                bases = [
                    base.id for base in node.bases if isinstance(base, ast.Name)
                ]
                methods = {
                    item.name
                    for item in node.body
                    if isinstance(item, ast.FunctionDef)
                    and not item.name.startswith("_")
                }
                found[node.name] = (bases, methods)
    return found


def _all_methods(classes, name, seen=None):
    seen = seen if seen is not None else set()
    if name in seen or name not in classes:
        return set()
    seen.add(name)
    bases, methods = classes[name]
    out = set(methods)
    for base in bases:
        out |= _all_methods(classes, base, seen)
    return out


def _accessors():
    """Map FLExProject property name -> Operations class it returns.

    FLExProject stores each Operations instance on a private attribute in
    __init__ (``self._scrbook_ops = ScrBookOperations(self)``) and exposes
    it through a property returning that attribute. One accessor imports
    its class under an alias (``WordformOperations as
    WfiWordformOperations``), so import aliases are resolved first --
    without that, ``project.Wordforms`` would look like a phantom.
    """
    tree = ast.parse(FLEXPROJECT.read_text(encoding="utf-8"), filename=str(FLEXPROJECT))
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.asname:
                    aliases[alias.asname] = alias.name
    stored = {}
    properties = {}
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for item in cls.body:
            if not isinstance(item, ast.FunctionDef):
                continue
            for node in ast.walk(item):
                if (
                    isinstance(node, ast.Assign)
                    and isinstance(node.value, ast.Call)
                    and isinstance(node.value.func, ast.Name)
                ):
                    class_name = aliases.get(
                        node.value.func.id, node.value.func.id
                    )
                    if class_name.endswith("Operations"):
                        for target in node.targets:
                            if isinstance(target, ast.Attribute):
                                stored[target.attr] = class_name
                if (
                    isinstance(node, ast.Return)
                    and isinstance(node.value, ast.Attribute)
                    and not item.name.startswith("_")
                ):
                    properties[item.name] = node.value.attr
    return {
        name: stored[attr] for name, attr in properties.items() if attr in stored
    }


def _sections(text):
    """Map catalog heading class name -> combined section text."""
    sections = {}
    for part in re.split(r"^###\s+", text, flags=re.M)[1:]:
        match = re.match(r"([A-Za-z]+Operations)\b", part)
        if match:
            sections[match.group(1)] = sections.get(match.group(1), "") + part
    return sections


_CLASSES = _classes()
_OPERATIONS = {name for name in _CLASSES if name.endswith("Operations")}
_ACCESSORS = _accessors()
_TEXT = REFERENCE.read_text(encoding="utf-8")
_SECTIONS = _sections(_TEXT)
_CATALOGED = sorted(_OPERATIONS - set(ALLOWLIST))
_ROWS = sorted(
    {
        (accessor, method)
        for line in _TEXT.splitlines()
        if line.startswith("####")
        for accessor, method in re.findall(r"`project\.(\w+)\.(\w+)\(", line)
    }
)


def test_operations_class_names_are_unique():
    # _classes() keys by name, so a duplicate definition would silently
    # shadow; count definitions directly instead.
    counts = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        if path.name == "__init__.py" or "tests" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.endswith("Operations"):
                counts[node.name] = counts.get(node.name, 0) + 1
    dupes = {name: n for name, n in counts.items() if n > 1}
    assert not dupes, f"duplicate *Operations class names: {dupes}"


@pytest.mark.parametrize("name", _CATALOGED)
def test_operations_class_has_catalog_section(name):
    assert name in _SECTIONS, (
        f"{name} has no ### {name} catalog section in "
        "docs/FUNCTION_REFERENCE.md: add one (Recent Additions) listing "
        "its public methods, or allowlist it in "
        "tests/test_ratchet_function_reference_parity.py with a reason"
    )
    accessors = [a for a, cls in _ACCESSORS.items() if cls == name]
    if accessors:
        assert any(
            f"project.{accessor}" in _SECTIONS[name] for accessor in accessors
        ), (
            f"the {name} catalog section never names its accessor "
            f"({' / '.join('project.' + a for a in accessors)}); "
            "catalog rows must use the real FLExProject property name"
        )


@pytest.mark.parametrize("name", sorted(ALLOWLIST))
def test_allowlist_entry_is_not_stale(name):
    assert ALLOWLIST[name].strip(), f"allowlist entry {name} needs a reason"
    assert name in _OPERATIONS, (
        f"allowlisted {name} no longer exists; remove it from ALLOWLIST in "
        "tests/test_ratchet_function_reference_parity.py"
    )
    assert name not in _SECTIONS, (
        f"allowlisted {name} now has a catalog section; remove it from "
        "ALLOWLIST in tests/test_ratchet_function_reference_parity.py"
    )


@pytest.mark.parametrize("name", sorted(_SECTIONS))
def test_catalog_heading_is_a_real_class(name):
    assert name in _OPERATIONS or name in HEADING_ALLOWLIST, (
        f"docs/FUNCTION_REFERENCE.md has a ### {name} section but no such "
        "class exists; remove the section or allowlist it as a pointer in "
        "tests/test_ratchet_function_reference_parity.py with a reason"
    )


@pytest.mark.parametrize("name", sorted(HEADING_ALLOWLIST))
def test_heading_allowlist_entry_is_not_stale(name):
    assert HEADING_ALLOWLIST[name].strip(), (
        f"heading allowlist entry {name} needs a reason"
    )
    assert name in _SECTIONS, (
        f"allowlisted heading {name} no longer exists; remove it from "
        "HEADING_ALLOWLIST in tests/test_ratchet_function_reference_parity.py"
    )
    assert name not in _OPERATIONS, (
        f"allowlisted heading {name} is now a real class; remove it from "
        "HEADING_ALLOWLIST in tests/test_ratchet_function_reference_parity.py"
    )


@pytest.mark.parametrize("accessor,method", _ROWS)
def test_catalog_row_names_real_accessor_and_method(accessor, method):
    assert accessor in _ACCESSORS, (
        f"catalog row project.{accessor}.{method} names an accessor "
        "FLExProject does not have; use the real property name"
    )
    class_name = _ACCESSORS[accessor]
    assert method in _all_methods(_CLASSES, class_name), (
        f"catalog row project.{accessor}.{method} names a method "
        f"{class_name} does not have (inherited included); fix or "
        "remove the row"
    )
