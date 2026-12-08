#
#   object_resolution_inventory.py
#
#   Inventory of typed object resolution sites (decision record
#   docs/decisions/02-typed-object-resolution.md).
#
#   Walks the AST of every module under flexicon/code/ and reports three
#   kinds of site:
#
#   - resolver: a private ``__Resolve*`` / ``__Get*Object`` method, with the
#     inputs it accepts and how (or whether) it checks the type;
#   - helper: a call to one of the BaseOperations helpers the decision moves
#     onto the module (``_GetObject``, ``_UnwrapLcm``, ``_UnwrapLcmObject``,
#     ``_GetTypedOwner``, ``_GetTypedElements``);
#   - cast: a direct ``cast_to_concrete(x)`` or ``I<Name>(x)`` interface cast,
#     marked *in resolver* (it goes when its resolver goes) or *direct*.
#
#   Usage:
#       python scripts/object_resolution_inventory.py            # summary
#       python scripts/object_resolution_inventory.py --remaining [FOLDER]
#       python scripts/object_resolution_inventory.py --markdown OUT.md
#
#   Platform: Python 3 (no pythonnet needed)
#
#   Copyright 2026
#

import argparse
import ast
import pathlib
import re
import sys
from dataclasses import dataclass, field

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE_ROOT = REPO_ROOT / "flexicon" / "code"

# The module that owns resolution; its own casts are the point.
RESOLUTION_MODULE = "Shared/object_resolution.py"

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
HELPERS = ("_GetObject", "_UnwrapLcm", "_UnwrapLcmObject", "_GetTypedOwner",
           "_GetTypedElements")
DELETED_HELPERS = ("_GetObject", "_UnwrapLcm", "_UnwrapLcmObject")

FOLDERS = ("Lexicon", "Grammar", "Notebook", "Lists", "TextsWords",
           "Discourse")

# Private methods whose names match the resolver pattern but do not turn an
# object/HVO argument into an LCM object. (path, qualname) -> reason.
NOT_RESOLVERS = {
    ("BaseOperations.py", "BaseOperations.__ResolveFeatStrucOperand"):
        "builds a feature-structure operand from names/values, not an "
        "object or HVO",
    ("Grammar/PhonologicalRuleOperations.py",
     "PhonologicalRuleOperations.__ResolveBoundary"):
        "looks a boundary marker up by its name",
    ("Lexicon/ExampleOperations.py", "ExampleOperations.__ResolvePublication"):
        "looks a publication up by name or object (candidate 5 territory)",
    ("Lexicon/LexSenseOperations.py", "LexSenseOperations.__ResolvePublication"):
        "looks a publication up by name or object (candidate 5 territory)",
}


@dataclass
class Site:
    path: str            # relative to flexicon/code, forward slashes
    line: int
    function: str        # qualified name of the enclosing def
    kind: str            # resolver | not a resolver | helper | cast
    detail: str          # resolver: expected type; helper: name; cast: target
    accepts: str = ""    # resolver only: obj/hvo/guid
    check: str = ""      # resolver only: how the type is checked
    where: str = ""      # cast only: in resolver | direct
    extra: dict = field(default_factory=dict)

    @property
    def folder(self):
        head = self.path.split("/")[0]
        return head if head in FOLDERS else "rest"


def _call_name(node):
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _is_interface_cast(node):
    f = node.func
    return (isinstance(f, ast.Name) and INTERFACE_NAME.match(f.id)
            and f.id not in NON_OBJECT_INTERFACES
            and len(node.args) == 1 and not node.keywords)


def _interfaces_in(node):
    names = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and _is_interface_cast(n):
            names.append(n.func.id)
    return names


def _resolver_profile(fn):
    """(expected, accepts, check) for one resolver definition."""
    src_names = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
    strings = [n.value for n in ast.walk(fn)
               if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    accepts = ["obj"]
    if "int" in src_names or any(isinstance(n, ast.Call) and _call_name(n) in
                                 ("_GetObject", "Object") for n in ast.walk(fn)):
        accepts.append("hvo")
    if "str" in src_names or "Guid" in src_names:
        accepts.append("guid")

    casts = _interfaces_in(fn)
    in_try = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Try):
            for b in n.body:
                in_try.update(_interfaces_in(b))
    class_checks = any(isinstance(n, ast.Attribute) and n.attr == "ClassName"
                       for n in ast.walk(fn))
    calls = {_call_name(n) for n in ast.walk(fn) if isinstance(n, ast.Call)}
    if class_checks:
        check = "ClassName"
    elif in_try:
        check = "try-cast"
    elif casts:
        check = "hard cast"
    elif "cast_to_concrete" in calls:
        check = "none (cast only)"
    elif "require_lcm_object" in calls:
        check = "none (not-a-builtin only)"
    else:
        check = "none"

    doc = ast.get_docstring(fn) or ""
    m = re.search(r"\bI[A-Z][A-Za-z]+\b", doc)
    expected = casts[0] if casts else (m.group(0) if m else "?")
    for s in strings:
        if expected == "?" and re.fullmatch(r"I[A-Z][A-Za-z]+", s):
            expected = s
    return expected, "/".join(accepts), check


def scan_file(path, root=CODE_ROOT):
    rel = path.relative_to(root).as_posix()
    if rel == RESOLUTION_MODULE:
        return []
    tree = ast.parse(path.read_text(encoding="utf-8"))
    sites = []
    stack = []

    def qual():
        return ".".join(stack) if stack else "<module>"

    def in_resolver():
        return any(RESOLVER_NAME.match(s) for s in stack)

    class V(ast.NodeVisitor):
        def visit_ClassDef(self, n):
            stack.append(n.name)
            self.generic_visit(n)
            stack.pop()

        def visit_FunctionDef(self, n):
            stack.append(n.name)
            if RESOLVER_NAME.match(n.name):
                q = qual()
                reason = NOT_RESOLVERS.get((rel, q))
                if reason:
                    sites.append(Site(rel, n.lineno, q, "not a resolver",
                                      reason))
                else:
                    expected, accepts, check = _resolver_profile(n)
                    sites.append(Site(rel, n.lineno, q, "resolver", expected,
                                      accepts=accepts, check=check))
            self.generic_visit(n)
            stack.pop()

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Call(self, n):
            name = _call_name(n)
            if name in HELPERS and isinstance(n.func, ast.Attribute):
                sites.append(Site(rel, n.lineno, qual(), "helper", name))
            elif name == "cast_to_concrete" or _is_interface_cast(n):
                target = "cast_to_concrete" if name == "cast_to_concrete" \
                    else n.func.id
                sites.append(Site(rel, n.lineno, qual(), "cast", target,
                                  where="in resolver" if in_resolver()
                                  else "direct"))
            self.generic_visit(n)

    V().visit(tree)
    return sites


def scan(root=CODE_ROOT):
    sites = []
    for path in sorted(root.rglob("*.py")):
        sites.extend(scan_file(path, root))
    sites.sort(key=lambda s: (s.path, s.line))
    return sites


COLUMNS = ("resolvers", "not-resolvers", "helper calls", "casts in resolver",
           "direct casts")


def _counts(sites):
    rows = {}
    for s in sites:
        if s.kind == "resolver":
            col = "resolvers"
        elif s.kind == "not a resolver":
            col = "not-resolvers"
        elif s.kind == "helper":
            col = "helper calls"
        elif s.where == "in resolver":
            col = "casts in resolver"
        else:
            col = "direct casts"
        rows[(s.folder, col)] = rows.get((s.folder, col), 0) + 1
    return rows


def _summary(sites):
    rows = _counts(sites)
    out = ["folder      " + "  ".join(COLUMNS)]
    for folder in FOLDERS + ("rest", "TOTAL"):
        cells = []
        for col in COLUMNS:
            if folder == "TOTAL":
                v = sum(n for (f, c), n in rows.items() if c == col)
            else:
                v = rows.get((folder, col), 0)
            cells.append(f"{v:>{len(col)}}")
        out.append(f"{folder:<11} " + "  ".join(cells))
    return "\n".join(out)


def _breakdown(sites, kind, attr):
    tally = {}
    for s in sites:
        if s.kind == kind:
            key = getattr(s, attr)
            tally[key] = tally.get(key, 0) + 1
    return ", ".join(f"{k}: {v}" for k, v in sorted(tally.items(),
                                                     key=lambda kv: -kv[1]))


def _markdown(sites):
    resolvers = [s for s in sites if s.kind == "resolver"]
    out = [
        "# Typed object resolution: inventory of resolver sites",
        "",
        "Generated by `python scripts/object_resolution_inventory.py "
        "--markdown specs/typed-object-resolution/inventory.md`. Do not "
        "edit by hand; fix the script's rules or `NOT_RESOLVERS` and "
        "regenerate.",
        "",
        "Three kinds of site in `flexicon/code/` move onto "
        "`Shared/object_resolution.py`:",
        "",
        "- **resolver**: a private `__Resolve*` / `__Get*Object` method. "
        "`Accepts` is what it takes today (`obj`, `hvo`, `guid`); `Check` is "
        "how it checks the type: `ClassName` (compares `ClassName`), "
        "`try-cast` (an interface cast inside `try`), `hard cast` (an "
        "interface cast that lets the CLR error escape), `none (cast only)` "
        "(`cast_to_concrete` with no check), `none (not-a-builtin only)` "
        "(`require_lcm_object`, which only rejects `str`/`None`/builtins), "
        "or `none`. `Expected` is the interface it casts to or names in its "
        "docstring. **not a resolver** rows match the name pattern but take "
        "something else (a name, a value), each with its reason.",
        "- **helper**: a call to a `BaseOperations` helper the decision moves "
        "onto the module (`_GetObject`, `_UnwrapLcm`, `_UnwrapLcmObject`, "
        "`_GetTypedOwner`, `_GetTypedElements`).",
        "- **cast**: a direct `cast_to_concrete(x)` or `I<Name>(x)` interface "
        "cast. *in resolver* casts go with their resolver; *direct* casts "
        "are what the AST contract flags.",
        "",
        "## Summary",
        "",
        "```",
        _summary(sites),
        "```",
        "",
        f"Resolver type checks: {_breakdown(sites, 'resolver', 'check')}.",
        "",
        f"Resolver inputs: {_breakdown(sites, 'resolver', 'accepts')}.",
        "",
        f"Helper calls: {_breakdown(sites, 'helper', 'detail')}.",
        "",
        f"Resolvers: {len(resolvers)} in "
        f"{len({s.path for s in resolvers})} files.",
        "",
    ]
    for folder in FOLDERS + ("rest",):
        rows = [s for s in sites if s.folder == folder]
        if not rows:
            continue
        out += [f"## {folder}", ""]
        res = [s for s in rows if s.kind in ("resolver", "not a resolver")]
        if res:
            out += ["### Resolvers", "",
                    "| Site | Method | Expected | Accepts | Check |",
                    "|---|---|---|---|---|"]
            for s in res:
                if s.kind == "resolver":
                    out.append(f"| `{s.path}:{s.line}` | `{s.function}` | "
                               f"`{s.detail}` | {s.accepts} | {s.check} |")
                else:
                    out.append(f"| `{s.path}:{s.line}` | `{s.function}` | "
                               f"not a resolver | | {s.detail} |")
            out.append("")
        other = [s for s in rows if s.kind in ("helper", "cast")]
        if other:
            out += ["### Helper calls and casts", "",
                    "| Site | Function | Kind | Target | Where |",
                    "|---|---|---|---|---|"]
            for s in other:
                out.append(f"| `{s.path}:{s.line}` | `{s.function}` | "
                           f"{s.kind} | `{s.detail}` | {s.where} |")
            out.append("")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", metavar="OUT")
    parser.add_argument("--remaining", nargs="?", const="ALL",
                        metavar="FOLDER",
                        help="list remaining resolvers, helper calls and "
                             "direct casts (optionally for one folder: "
                             "Lexicon, ..., rest)")
    args = parser.parse_args(argv)
    sites = scan()
    if args.markdown:
        pathlib.Path(args.markdown).write_text(_markdown(sites) + "\n",
                                               encoding="utf-8")
        print(f"[OK] wrote {args.markdown}")
    if args.remaining:
        # _GetTypedOwner / _GetTypedElements stay (decision 7); only the
        # helpers the decision deletes count as remaining.
        rows = [s for s in sites
                if (s.kind in ("resolver", "cast") or
                    (s.kind == "helper" and s.detail in DELETED_HELPERS))
                and (args.remaining == "ALL" or s.folder == args.remaining)]
        for s in rows:
            print(f"{s.path}:{s.line}  {s.kind:<8} {s.detail:<26} "
                  f"{s.where:<11} {s.function}")
        print(f"[INFO] {len(rows)} site(s) remaining")
        return 0
    print(_summary(sites))
    return 0


if __name__ == "__main__":
    sys.exit(main())
