#
#   scan_resolution.py
#
#   Static AST check for object resolution outside the resolution module
#   (decision record docs/decisions/02-typed-object-resolution.md, contract
#   step). Every object-or-HVO-or-GUID argument resolves through
#   BaseOperations._Resolve / Shared/object_resolution.py, and every cast to
#   a concrete interface goes through its concrete() / is_a() helpers; a
#   private resolver or a hand-written interface cast duplicates that logic
#   and drifts from it.
#
#   Runs anywhere -- pure ``ast`` module, no FieldWorks/pythonnet required.
#
#   Platform: Python 3.8+
#   Copyright 2026
#

"""
Find private resolvers and direct interface casts under flexicon/code.

Outside ``Shared/object_resolution.py`` the check flags:

- ``resolver``: a method named ``__Resolve*`` or ``__Get*Object``;
- ``cast``: a call to ``cast_to_concrete(x)``, or a one-argument call to an
  LCM interface name, ``I<Name>(x)`` (``ILexEntry(obj)``). Interfaces that
  are not LCM object classes (``ITsString``, ``IMultiString``, ...) are not
  object resolution and are not flagged.

An allowlist key is ``(relative path, qualified name, what)``, where *what*
is ``"resolver"`` or the cast's target (``"IFsClosedFeature"``,
``"cast_to_concrete"``). Each entry carries a one-line reason; an entry that
no longer matches a site is stale and fails the contract.
"""

import ast
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCAN_ROOT = REPO_ROOT / "flexicon" / "code"
SKIP_FILES = {"Shared/object_resolution.py"}

RESOLVER_NAME = re.compile(r"^__(Resolve\w*|Get\w*Object)$")
INTERFACE_NAME = re.compile(r"^I[A-Z][A-Za-z]+$")
# Interfaces that are not LCM object classes: casting to them is not
# object resolution.
NON_OBJECT_INTERFACES = {
    "ITsString", "ITsStrBldr", "ITsTextProps", "ITsPropsBldr",
    "IFwMetaDataCacheManaged", "IFwMetaDataCache", "IMultiString",
    "IMultiUnicode", "IMultiAccessorBase", "IActionHandler",
    "ISilDataAccess", "ISilDataAccessManaged", "IWritingSystemManager",
}

_FEATURE_SYSTEM = "feature-system cast; the feature system is candidate 3"
_FS_REASONS = {
    "IFsClosedFeature": "ValuesOC is declared on IFsClosedFeature; " + _FEATURE_SYSTEM,
    "IFsSymFeatVal": "symbolic feature value view; " + _FEATURE_SYSTEM,
    "IFsFeatDefn": "feature definition view; " + _FEATURE_SYSTEM,
    "IFsComplexFeature": "complex feature view; " + _FEATURE_SYSTEM,
    "IFsFeatStrucType": "feature structure type view; " + _FEATURE_SYSTEM,
    "IFsFeatStruc": "feature structure view; " + _FEATURE_SYSTEM,
    "IFsClosedValue": "closed value view; " + _FEATURE_SYSTEM,
    "IFsComplexValue": "complex value view; " + _FEATURE_SYSTEM,
}


def _feature_casts(relpath, sites):
    return {(relpath, qualname, target): _FS_REASONS[target]
            for qualname, target in sites}


# (relative path, qualified name, "resolver" | cast target) -> reason.
ALLOWLIST = {
    # Methods whose names match the resolver pattern but do not turn an
    # object or HVO argument into an LCM object.
    ("BaseOperations.py", "BaseOperations.__ResolveFeatStrucOperand", "resolver"):
        "builds a feature-structure operand from names and values, not an "
        "object or HVO",
    ("Grammar/PhonologicalRuleOperations.py",
     "PhonologicalRuleOperations.__ResolveBoundary", "resolver"):
        "looks a boundary marker up by its name",
    ("Lexicon/ExampleOperations.py", "ExampleOperations.__ResolvePublication",
     "resolver"):
        "looks a publication up by name (possibility items are candidate 5)",
    ("Lexicon/LexSenseOperations.py", "LexSenseOperations.__ResolvePublication",
     "resolver"):
        "looks a publication up by name (possibility items are candidate 5)",
    ("Shared/wrapper_base.py", "LCMObjectWrapper.AsICmObject", "ICmObject"):
        "returns the base ICmObject view on purpose",
    **_feature_casts("BaseOperations.py", [
        ("BaseOperations._GetFeatureStruc", "IFsFeatStruc"),
        ("BaseOperations._GetFeatureStruc", "IFsClosedValue"),
        ("BaseOperations._GetFeatureStruc", "IFsComplexValue"),
        ("BaseOperations._CastFsFeatStruc", "IFsFeatStruc"),
        ("BaseOperations._CastFsClosedValue", "IFsClosedValue"),
        ("BaseOperations._CastFsComplexValue", "IFsComplexValue"),
    ]),
    **_feature_casts("Grammar/InflectionFeatureOperations.py", [
        ("InflectionFeatureOperations.Find", "IFsFeatDefn"),
        ("InflectionFeatureOperations.TypeFind", "IFsFeatStrucType"),
        ("InflectionFeatureOperations.Create", "IFsClosedFeature"),
        ("InflectionFeatureOperations.Create", "IFsComplexFeature"),
        ("InflectionFeatureOperations.CreateValue", "IFsClosedFeature"),
        ("InflectionFeatureOperations.CreateValue", "IFsSymFeatVal"),
        ("InflectionFeatureOperations.DeleteValue", "IFsClosedFeature"),
        ("InflectionFeatureOperations.__FeatStrucLabel", "IFsSymFeatVal"),
        ("InflectionFeatureOperations.__FeatStrucLabel", "IFsFeatDefn"),
        ("InflectionFeatureOperations.FeatureGetValues", "IFsClosedFeature"),
        ("InflectionFeatureOperations._cast_to_domain", "IFsClosedFeature"),
        ("InflectionFeatureOperations._walk_existing", "IFsClosedFeature"),
        ("InflectionFeatureOperations._handle_entry_children", "IFsClosedFeature"),
        ("InflectionFeatureOperations._CreateValueFromEntry", "IFsClosedFeature"),
        ("InflectionFeatureOperations._CreateValueFromEntry", "IFsSymFeatVal"),
        ("InflectionFeatureOperations.__CastFeatureDefn", "IFsClosedFeature"),
        ("InflectionFeatureOperations.__CastFeatureDefn", "IFsComplexFeature"),
        ("InflectionFeatureOperations.__CastFeatureDefn", "IFsFeatDefn"),
    ]),
    **_feature_casts("Grammar/PhonFeatureOperations.py", [
        ("PhonFeatureOperations.GetAll", "IFsClosedFeature"),
        ("PhonFeatureOperations.GetValues", "IFsClosedFeature"),
        ("PhonFeatureOperations.GetValues", "IFsSymFeatVal"),
        ("PhonFeatureOperations.Find", "IFsClosedFeature"),
        ("PhonFeatureOperations.Create", "IFsClosedFeature"),
        ("PhonFeatureOperations.CreateValue", "IFsClosedFeature"),
        ("PhonFeatureOperations.CreateValue", "IFsSymFeatVal"),
        ("PhonFeatureOperations.DeleteValue", "IFsClosedFeature"),
        ("PhonFeatureOperations.GetFeatureSpecs", "IFsClosedValue"),
        ("PhonFeatureOperations.GetFeatureSpecs", "IFsClosedFeature"),
        ("PhonFeatureOperations.GetFeatureSpecs", "IFsSymFeatVal"),
        ("PhonFeatureOperations.__FeatStrucLabel", "IFsSymFeatVal"),
        ("PhonFeatureOperations.__FeatStrucLabel", "IFsFeatDefn"),
        ("PhonFeatureOperations.GetSyncableProperties", "IFsClosedFeature"),
        ("PhonFeatureOperations.GetSyncableProperties", "IFsSymFeatVal"),
        ("PhonFeatureOperations.ApplySyncableProperties", "IFsClosedFeature"),
        ("PhonFeatureOperations.__ApplyValues", "IFsClosedFeature"),
        ("PhonFeatureOperations.__ApplyValues", "IFsSymFeatVal"),
        ("PhonFeatureOperations.__CreateValueWithGuid", "IFsSymFeatVal"),
        ("PhonFeatureOperations._cast_to_domain", "IFsClosedFeature"),
        ("PhonFeatureOperations._walk_existing", "IFsClosedFeature"),
        ("PhonFeatureOperations._handle_entry_children", "IFsClosedFeature"),
        ("PhonFeatureOperations._CreateValueFromEntry", "IFsClosedFeature"),
        ("PhonFeatureOperations._CreateValueFromEntry", "IFsSymFeatVal"),
    ]),
}


def _cast_target(node):
    """The cast's target name, or None if ``node`` is not a cast."""
    func = node.func
    if isinstance(func, ast.Name) and func.id == "cast_to_concrete":
        return "cast_to_concrete"
    if isinstance(func, ast.Attribute) and func.attr == "cast_to_concrete":
        return "cast_to_concrete"
    if (isinstance(func, ast.Name) and INTERFACE_NAME.match(func.id)
            and func.id not in NON_OBJECT_INTERFACES
            and len(node.args) == 1 and not node.keywords):
        return func.id
    return None


class _Visitor(ast.NodeVisitor):
    def __init__(self, relpath):
        self.relpath = relpath
        self.scope = []
        self.found = []

    def _add(self, line, rule, what, text):
        qualname = ".".join(self.scope) or "<module>"
        self.found.append((self.relpath, line, qualname, rule, what, text))

    def visit_ClassDef(self, node):
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_FunctionDef(self, node):
        self.scope.append(node.name)
        if RESOLVER_NAME.match(node.name):
            self._add(node.lineno, "resolver", "resolver", f"def {node.name}")
        self.generic_visit(node)
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        target = _cast_target(node)
        if target is not None:
            self._add(node.lineno, "cast", target, f"{target}(...)")
        self.generic_visit(node)


def scan_source(source, relpath="<snippet>"):
    """Sites in one source text: (relpath, line, qualname, rule, what, text)."""
    visitor = _Visitor(relpath)
    visitor.visit(ast.parse(source))
    return sorted(set(visitor.found))


def scan_tree(root=SCAN_ROOT):
    """All sites under ``root``, before the allowlist is applied."""
    found = []
    for path in sorted(root.rglob("*.py")):
        relpath = path.relative_to(root).as_posix()
        if relpath in SKIP_FILES:
            continue
        found.extend(scan_source(path.read_text(encoding="utf-8"), relpath))
    return found


def split_allowlisted(found, allowlist=ALLOWLIST):
    """(sites not allowlisted, allowlist keys that matched nothing)."""
    used = set()
    remaining = []
    for item in found:
        key = (item[0], item[2], item[4])
        if key in allowlist:
            used.add(key)
        else:
            remaining.append(item)
    return remaining, sorted(set(allowlist) - used)


if __name__ == "__main__":
    remaining, stale = split_allowlisted(scan_tree())
    for relpath, line, qualname, rule, _what, text in remaining:
        print(f"[FAIL] {relpath}:{line} {qualname} [{rule}] {text}")
    for key in stale:
        print(f"[FAIL] stale allowlist entry {key}")
    if not remaining and not stale:
        print(f"[OK] no private resolvers or direct casts outside "
              f"Shared/object_resolution.py ({len(ALLOWLIST)} allowlisted)")
