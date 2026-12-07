#
#   scan_membership.py
#
#   Static AST check for collection membership outside the Members module
#   (decision record docs/decisions/01-collection-membership.md, contract
#   step). Every find / test / remove of an LCM collection member compares
#   by HVO through flexicon/code/Shared/collection_membership.py; pythonnet
#   proxy identity is not object identity, so hand-rolled membership code
#   false-negates when a collection yields a different view of the object.
#
#   Runs anywhere -- pure ``ast`` module, no FieldWorks/pythonnet required.
#
#   Platform: Python 3.8+
#   Copyright 2026
#

"""
Find hand-rolled collection membership code under flexicon/code.

A *collection attribute* is an attribute whose name ends in one of the LCM
collection suffixes ``OS``, ``OC``, ``RS`` or ``RC`` (``entry.SensesOS``).
Outside ``Shared/collection_membership.py`` the check flags:

- ``hvo-compare``: an ``==`` / ``!=`` comparison involving the loop
  variable's own ``.Hvo`` (bare, ``getattr(v, "Hvo", ...)``, or
  ``int(...)``-wrapped) inside a ``for``
  loop, comprehension, or ``any()`` / ``all()`` generator that iterates a
  collection attribute (directly, or through ``list()`` / ``enumerate()``);
- ``remove`` / ``indexof`` / ``contains``: ``.Remove(`` / ``.IndexOf(`` /
  ``.Contains(`` called directly on a collection attribute;
- ``in``: ``x in <collection attribute>`` or ``x not in ...``.

``.Add(`` and ``.Insert(`` are not flagged: adding by object is correct.
Sites that must stay hand-rolled are listed in ``ALLOWLIST`` with a reason.
"""

import ast
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCAN_ROOT = REPO_ROOT / "flexicon" / "code"
SKIP_FILES = {"Shared/collection_membership.py"}

_COLLECTION_NAME = re.compile(r"^[A-Z][A-Za-z0-9_]*[a-z0-9](OS|OC|RS|RC)$")
_FLAGGED_METHODS = {"Remove": "remove", "IndexOf": "indexof", "Contains": "contains"}

# (relative path, qualified name, rule) -> reason. One line each.
ALLOWLIST = {
    ("Lexicon/AllomorphOperations.py", "AllomorphOperations.RemoveOrphaned", "remove"):
        "removes stale members whose IsValidObject is False; they have no "
        "usable HVO, so Members cannot address them",
}


def _is_collection_attr(node):
    return isinstance(node, ast.Attribute) and bool(_COLLECTION_NAME.match(node.attr))


def _collection_iterable(node):
    """The collection attribute ``node`` iterates, unwrapping list()/enumerate()."""
    while (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
           and node.func.id in ("list", "enumerate", "tuple", "reversed")
           and node.args):
        node = node.args[0]
    return node if _is_collection_attr(node) else None


def _target_names(target):
    """Loop variable names bound by a for-target (``x``, ``i, x``)."""
    if isinstance(target, ast.Name):
        return {target.id}
    if isinstance(target, (ast.Tuple, ast.List)):
        names = set()
        for elt in target.elts:
            names |= _target_names(elt)
        return names
    return set()


def _is_own_hvo(node, names):
    """``v.Hvo``, ``getattr(v, "Hvo", ...)`` or ``int(...)`` of either, for a
    loop variable ``v``."""
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "int" and len(node.args) == 1):
        node = node.args[0]
    if isinstance(node, ast.Attribute) and node.attr == "Hvo":
        owner = node.value
    elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
          and node.func.id == "getattr" and len(node.args) >= 2
          and isinstance(node.args[1], ast.Constant) and node.args[1].value == "Hvo"):
        owner = node.args[0]
    else:
        return False
    return isinstance(owner, ast.Name) and owner.id in names


def _hvo_compares(nodes, names):
    """Line numbers of ==/!= comparisons on a loop variable's own .Hvo."""
    lines = []
    for root in nodes:
        for node in ast.walk(root):
            if not isinstance(node, ast.Compare):
                continue
            if not all(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops):
                continue
            if any(_is_own_hvo(side, names) for side in [node.left, *node.comparators]):
                lines.append(node.lineno)
    return lines


class _Visitor(ast.NodeVisitor):
    def __init__(self, relpath):
        self.relpath = relpath
        self.scope = []
        self.found = []

    def _add(self, line, rule, text):
        self.found.append((self.relpath, line, ".".join(self.scope) or "<module>", rule, text))

    def _scoped(self, node):
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    visit_ClassDef = visit_FunctionDef = visit_AsyncFunctionDef = _scoped

    def visit_For(self, node):
        coll = _collection_iterable(node.iter)
        if coll is not None:
            for line in _hvo_compares(node.body, _target_names(node.target)):
                self._add(line, "hvo-compare", f"for ... in .{coll.attr}")
        self.generic_visit(node)

    def _comprehension(self, node):
        for gen in node.generators:
            coll = _collection_iterable(gen.iter)
            if coll is None:
                continue
            parts = list(gen.ifs)
            parts += [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
            for line in _hvo_compares(parts, _target_names(gen.target)):
                self._add(line, "hvo-compare", f"comprehension over .{coll.attr}")
        self.generic_visit(node)

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comprehension

    def visit_Call(self, node):
        func = node.func
        if (isinstance(func, ast.Attribute) and func.attr in _FLAGGED_METHODS
                and _is_collection_attr(func.value)):
            self._add(node.lineno, _FLAGGED_METHODS[func.attr],
                      f".{func.value.attr}.{func.attr}(...)")
        self.generic_visit(node)

    def visit_Compare(self, node):
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.In, ast.NotIn)) and _is_collection_attr(right):
                self._add(node.lineno, "in", f"x in .{right.attr}")
        self.generic_visit(node)


def scan_source(source, relpath="<snippet>"):
    """Violations in one source text: (relpath, line, qualname, rule, text)."""
    visitor = _Visitor(relpath)
    visitor.visit(ast.parse(source))
    return sorted(set(visitor.found))


def scan_tree(root=SCAN_ROOT):
    """All violations under ``root``, before the allowlist is applied."""
    found = []
    for path in sorted(root.rglob("*.py")):
        relpath = path.relative_to(root).as_posix()
        if relpath in SKIP_FILES:
            continue
        found.extend(scan_source(path.read_text(encoding="utf-8"), relpath))
    return found


def split_allowlisted(found, allowlist=ALLOWLIST):
    """(violations not allowlisted, allowlist keys that matched nothing)."""
    used = set()
    remaining = []
    for item in found:
        key = (item[0], item[2], item[3])
        if key in allowlist:
            used.add(key)
        else:
            remaining.append(item)
    return remaining, sorted(set(allowlist) - used)


if __name__ == "__main__":
    remaining, stale = split_allowlisted(scan_tree())
    for relpath, line, qualname, rule, text in remaining:
        print(f"[FAIL] {relpath}:{line} {qualname} [{rule}] {text}")
    for key in stale:
        print(f"[FAIL] stale allowlist entry {key}")
    if not remaining and not stale:
        print("[OK] no hand-rolled collection membership outside Members")
