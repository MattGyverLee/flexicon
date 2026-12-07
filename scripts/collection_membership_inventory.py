#
#   collection_membership_inventory.py
#
#   Inventory of identity checks on LCM owning and reference collections
#   (decision record docs/decisions/01-collection-membership.md, issue #893).
#
#   Walks the AST of every module under flexicon/code/ and reports each site
#   that decides object identity: `.Hvo` comparisons, `.Remove(` /
#   `.IndexOf(` / `.Contains(` calls, Python `in` tests against a
#   collection, and calls to the private by-HVO helpers. Each site is marked
#   *collection* (an identity check on an OS/OC/RS/RC collection, which moves
#   onto `Members`) or *single object* (out of scope), with its collection
#   kind where it has one.
#
#   Usage:
#       python scripts/collection_membership_inventory.py            # summary
#       python scripts/collection_membership_inventory.py --remaining [FOLDER]
#       python scripts/collection_membership_inventory.py --markdown OUT.md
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
from dataclasses import dataclass

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE_ROOT = REPO_ROOT / "flexicon" / "code"

# The module that owns membership by HVO; its own checks are the point.
MEMBERS_MODULE = "Shared/collection_membership.py"

COLLECTION_ATTR = re.compile(r"^[A-Z]\w*(OS|OC|RS|RC)$")
IDENTITY_CALLS = {"Remove", "IndexOf", "Contains"}
PRIVATE_HELPERS = {
    "_LcmObjectHvo",
    "_SameLcmObjectByHvo",
    "_IndexInOwningSequenceByHvo",
    "__OwningSequenceContainsHvo",
    "__FindMemberByHvo",
}
# Wrappers that pass the iterable straight through.
PASSTHROUGH_CALLS = {"enumerate", "list", "tuple", "reversed", "iter", "sorted"}

FOLDERS = ("Lexicon", "Grammar", "Notebook", "Lists", "TextsWords",
           "Discourse")


@dataclass
class Site:
    path: str          # relative to flexicon/code, forward slashes
    line: int
    function: str
    spelling: str      # hvo-compare | Remove | IndexOf | Contains | in | helper
    classification: str  # collection | single object
    kind: str          # OS | OC | RS | RC | "" (single object) | "?"
    collection: str    # the collection expression, or the reason
    source: str        # the source line, stripped

    @property
    def folder(self):
        head = self.path.split("/")[0]
        return head if head in FOLDERS else "rest"


def _attr_kind(node):
    """Suffix kind if node is `<expr>.<Name>OS|OC|RS|RC`, else None."""
    if isinstance(node, ast.Attribute) and COLLECTION_ATTR.match(node.attr):
        return node.attr[-2:]
    return None


def _hvo_read_target(n):
    """`x` for `x.Hvo` or `getattr(x, "Hvo", ...)`, else None."""
    if isinstance(n, ast.Attribute) and n.attr == "Hvo":
        return n.value
    if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id == "getattr" and len(n.args) >= 2
            and isinstance(n.args[1], ast.Constant) and n.args[1].value == "Hvo"):
        return n.args[0]
    return None


def _mentions_hvo(node):
    return any(_hvo_read_target(n) is not None for n in ast.walk(node))


def _hvo_owner_names(operands):
    """Names `x` that appear as `x.Hvo` (or getattr(x, "Hvo")) in the operands."""
    names = set()
    for o in operands:
        for n in ast.walk(o):
            target = _hvo_read_target(n)
            if isinstance(target, ast.Name):
                names.add(target.id)
    return names


class _FunctionScope:
    """Simple name -> assigned expression map for one function body."""

    def __init__(self, func):
        self.assigns = {}
        self.loop_vars = {}
        for node in ast.walk(func):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        self.assigns.setdefault(tgt.id, []).append(node.value)
            elif isinstance(node, (ast.For, ast.comprehension)):
                for name in _target_names(node.target):
                    self.loop_vars.setdefault(name, []).append(node.iter)

    def resolve(self, expr, depth=0):
        """Follow names and passthrough calls to a collection attribute.

        Returns (kind, ast-node) or (None, node).
        """
        if depth > 6 or expr is None:
            return None, expr
        kind = _attr_kind(expr)
        if kind:
            return kind, expr
        if isinstance(expr, ast.Call):
            fname = _call_name(expr)
            if fname in PASSTHROUGH_CALLS and expr.args:
                return self.resolve(expr.args[0], depth + 1)
            # getattr(owner, "SensesOS")
            if fname == "getattr" and len(expr.args) >= 2:
                const = expr.args[1]
                if isinstance(const, ast.Constant) and isinstance(
                        const.value, str) and COLLECTION_ATTR.match(const.value):
                    return const.value[-2:], expr
            return None, expr
        if isinstance(expr, ast.Name):
            values = self.assigns.get(expr.id, [])
            for value in values:
                kind, node = self.resolve(value, depth + 1)
                if kind:
                    return kind, node
            if len(values) == 1:
                return None, self.resolve(values[0], depth + 1)[1]
        if isinstance(expr, ast.Subscript):
            return self.resolve(expr.value, depth + 1)
        return None, expr


def _target_names(target):
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        out = []
        for elt in target.elts:
            out.extend(_target_names(elt))
        return out
    return []


def _call_name(call):
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _parents(tree):
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    return parents


def _enclosing(node, parents, types):
    cur = parents.get(node)
    while cur is not None and not isinstance(cur, types):
        cur = parents.get(cur)
    return cur


def _qualname(node, parents):
    names = []
    cur = node
    while cur is not None:
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef,
                            ast.ClassDef)):
            names.append(cur.name)
        cur = parents.get(cur)
    return ".".join(reversed(names)) or "<module>"


def _iteration_sources(node, parents):
    """(iterable, loop-variable names) of every for-loop / comprehension whose
    body contains node (innermost first). any()/all() take a generator, so
    they are covered as comprehensions."""
    out = []
    child = node
    cur = parents.get(node)
    while cur is not None:
        if isinstance(cur, ast.For) and child is not cur.iter \
                and child is not cur.target:
            out.append((cur.iter, set(_target_names(cur.target))))
        elif isinstance(cur, (ast.ListComp, ast.SetComp, ast.GeneratorExp,
                              ast.DictComp)):
            for gen in cur.generators:
                out.append((gen.iter, set(_target_names(gen.target))))
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            break
        child = cur
        cur = parents.get(cur)
    return out


def _seg(source_lines, node):
    return source_lines[node.lineno - 1].strip()


def scan_file(path):
    rel = path.relative_to(CODE_ROOT).as_posix()
    if rel == MEMBERS_MODULE:
        return []
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    lines = text.splitlines()
    parents = _parents(tree)
    scopes = {}

    def scope_for(node):
        func = _enclosing(node, parents, (ast.FunctionDef,
                                          ast.AsyncFunctionDef))
        if func is None:
            return _FunctionScope(ast.Module(body=[], type_ignores=[])), None
        if func not in scopes:
            scopes[func] = _FunctionScope(func)
        return scopes[func], func

    sites = []

    def add(node, spelling, kind, coll):
        cls = "collection" if kind else "single object"
        sites.append(Site(rel, node.lineno, _qualname(node, parents),
                          spelling, cls, kind or "", coll,
                          _seg(lines, node)))

    for node in ast.walk(tree):
        # ---- .Hvo comparisons --------------------------------------------
        if isinstance(node, ast.Compare) and any(
                isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops):
            operands = [node.left] + list(node.comparators)
            if not any(_mentions_hvo(o) for o in operands):
                continue
            scope, _ = scope_for(node)
            kind = None
            coll = "comparison of two single objects"
            # `seq[i].Hvo == target` with seq a collection
            for o in operands:
                for sub in ast.walk(o):
                    if isinstance(sub, ast.Subscript):
                        k, n = scope.resolve(sub.value)
                        if k:
                            kind, coll = k, ast.unparse(n)
            if not kind:
                # Only the loop variable's own HVO makes this membership;
                # `sense.MorphoSyntaxAnalysisRA.Hvo == msa.Hvo` inside a
                # SensesOS loop compares two single objects.
                hvo_owners = _hvo_owner_names(operands)
                iters = [(it, names) for it, names in
                         _iteration_sources(node, parents)
                         if names & hvo_owners]
                for it, _names in iters:
                    k, n = scope.resolve(it)
                    if k:
                        kind, coll = k, ast.unparse(n)
                        break
                else:
                    # loop variable of a for over a non-collection iterable
                    if iters:
                        coll = "scan over " + ast.unparse(iters[0][0])[:60]
            add(node, "hvo-compare", kind, coll)

        # ---- Python `in` tests ------------------------------------------
        elif isinstance(node, ast.Compare) and any(
                isinstance(op, (ast.In, ast.NotIn)) for op in node.ops):
            scope, _ = scope_for(node)
            for comp in node.comparators:
                k, n = scope.resolve(comp)
                if k:
                    add(node, "in", k, ast.unparse(n))
                elif isinstance(n, ast.Call) and _call_name(n) == "getattr":
                    # getattr(owner, <computed name>): decided in OVERRIDES
                    add(node, "in", None, ast.unparse(n))

        # ---- .Remove / .IndexOf / .Contains, private helpers -----------
        elif isinstance(node, ast.Call) and isinstance(node.func,
                                                       ast.Attribute):
            attr = node.func.attr
            if attr in IDENTITY_CALLS:
                scope, _ = scope_for(node)
                k, n = scope.resolve(node.func.value)
                coll = ast.unparse(n) if k else (
                    "receiver " + ast.unparse(node.func.value)[:60])
                add(node, attr, k, coll)
            elif attr in PRIVATE_HELPERS or any(
                    attr.endswith(h) for h in PRIVATE_HELPERS
                    if h.startswith("__")):
                add(node, "helper", "OS", attr)

    # Private helper definitions.
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                node.name in PRIVATE_HELPERS:
            add(node, "helper-def", "OS", node.name)

    return _apply_overrides(sites)


# Sites the rules cannot classify on their own, decided by reading the code.
# Key: (path, function, spelling, substring of the source line).
# Value: (classification, kind, reason).
OVERRIDES = {
    ("BaseOperations.py", "BaseOperations._SameLcmObjectByHvo",
     "hvo-compare", "member.Hvo"):
        ("collection", "OS", "private helper body; callers pass OS members"),
    ("BaseOperations.py", "BaseOperations._IndexInOwningSequenceByHvo",
     "hvo-compare", "sequence[i]"):
        ("collection", "OS", "private helper body; `sequence` is an OS"),
    ("FLExProject.py", "FLExProject.LexiconDeleteObject", "Remove",
     "collection.Remove"):
        ("collection", "OS/OC",
         "getattr(owner, prop_name), prop_name ends OS or OC"),
    ("FLExProject.py", "FLExProject.LexiconDeleteObject", "in",
     "obj in collection"):
        ("collection", "OS/OC",
         "getattr(owner, prop_name), prop_name ends OS or OC"),
    ("Grammar/MorphRuleOperations.py", "MorphRuleOperations.__FindMemberByHvo",
     "hvo-compare", "member.Hvo"):
        ("collection", "OS/RS", "private copy; `collection` is a parameter"),
    ("Grammar/StratumOperations.py", "StratumOperations.Delete",
     "hvo-compare", "slot.Hvo"):
        ("collection", "OS",
         "self.__Container() is StrataOS; absent stays a no-op (decision 6)"),
    ("Grammar/StratumOperations.py", "StratumOperations.Delete",
     "Remove", "container.Remove"):
        ("collection", "OS",
         "self.__Container() is StrataOS; absent stays a no-op (decision 6)"),
    ("Lexicon/LexEntryOperations.py",
     "LexEntryOperations.__OwningSequenceContainsHvo", "hvo-compare",
     "member.Hvo"):
        ("collection", "OS", "private copy; `sequence` is a parameter"),
    ("Lexicon/LexSenseOperations.py",
     "LexSenseOperations.__OwningSequenceContainsHvo", "hvo-compare",
     "member.Hvo"):
        ("collection", "OS", "private copy; `sequence` is a parameter"),
    ("Lexicon/MSAOperations.py", "MSAOperations.AddExceptionFeature",
     "hvo-compare", "item.Hvo"):
        ("collection", "RC", "self.__ExceptionFeatureRC(msa, side)"),
    ("Lexicon/MSAOperations.py", "MSAOperations.RemoveExceptionFeature",
     "hvo-compare", "linked.Hvo"):
        ("collection", "RC", "self.__ExceptionFeatureRC(msa, side)"),
    ("Lexicon/MSAOperations.py", "MSAOperations.RemoveExceptionFeature",
     "Remove", "rc.Remove"):
        ("collection", "RC", "self.__ExceptionFeatureRC(msa, side)"),
    ("Lexicon/SemanticDomainOperations.py",
     "SemanticDomainOperations.Delete._member_to_remove", "hvo-compare",
     "slot.Hvo"):
        ("collection", "OS",
         "SubPossibilitiesOS / PossibilitiesOS passed in; absent stays a "
         "no-op (decision 6)"),
    ("Lists/AgentOperations.py", "AgentOperations.Delete", "hvo-compare",
     "item.Hvo"):
        ("collection", "OC",
         "self._get_list_object() is AnalyzingAgentsOC; absent stays a "
         "no-op (decision 6)"),
    ("Lists/AgentOperations.py", "AgentOperations.Delete", "Remove",
     "agents_oc.Remove"):
        ("collection", "OC",
         "self._get_list_object() is AnalyzingAgentsOC; absent stays a "
         "no-op (decision 6)"),
    ("Lists/PossibilityListOperations.py",
     "PossibilityListOperations.Duplicate._insert_after", "hvo-compare",
     "member.Hvo"):
        ("collection", "OS",
         "SubPossibilitiesOS / PossibilitiesOS passed in (insert_after)"),
    ("PythonicWrapper.py", "PythonicWrapper.__contains__", "Contains",
     "obj.Contains"):
        ("single object", "",
         "generic `in` protocol for any wrapped .NET object; the kind is "
         "unknowable here (decision 4), so it stays"),
    ("Lexicon/AllomorphOperations.py", "AllomorphOperations.RemoveOrphaned",
     "hvo-compare", "allo.Hvo == lexeme_hvo"):
        ("single object", "",
         "is this alternate the entry's lexeme form (decision: out of scope)"),
    ("Lexicon/AllomorphOperations.py", "AllomorphOperations.RemoveOrphaned",
     "Remove", "entry_obj.AlternateFormsOS.Remove(allo)"):
        ("allowlisted", "OS",
         "removes a stale (IsValidObject False) member taken from the "
         "collection's own enumeration; it must not be resolved by HVO"),
    ("Lexicon/LexReferenceOperations.py",
     "LexReferenceOperations.GetComplexFormEntries", "hvo-compare",
     "cf.Hvo"):
        ("single object", "", "dedupe of a Python result list"),
    ("Lexicon/LexReferenceOperations.py",
     "LexReferenceOperations.GetComponentEntries", "hvo-compare",
     "comp.Hvo"):
        ("single object", "", "dedupe of a Python result list"),
}


def _apply_overrides(sites):
    for s in sites:
        for (path, func, spelling, needle), (cls, kind, why) in \
                OVERRIDES.items():
            if s.path == path and s.function == func and \
                    s.spelling == spelling and needle in s.source:
                s.classification, s.kind, s.collection = cls, kind, why
    return sites


def scan(root=CODE_ROOT):
    sites = []
    for path in sorted(root.rglob("*.py")):
        sites.extend(scan_file(path))
    sites.sort(key=lambda s: (s.path, s.line))
    return sites


def _summary(sites):
    rows = {}
    for s in sites:
        key = (s.folder, s.classification)
        rows[key] = rows.get(key, 0) + 1
    classes = ("collection", "single object", "allowlisted")
    out = ["folder        collection  single-object  allowlisted"]
    for folder in FOLDERS + ("rest",):
        out.append(f"{folder:<13} " + "  ".join(
            f"{rows.get((folder, c), 0):>{w}}"
            for c, w in zip(classes, (10, 13, 11))))
    out.append(f"{'TOTAL':<13} " + "  ".join(
        f"{sum(v for (f, k), v in rows.items() if k == c):>{w}}"
        for c, w in zip(classes, (10, 13, 11))))
    return "\n".join(out)


def _markdown(sites):
    out = [
        "# Collection membership: inventory of identity sites",
        "",
        "Generated by `python scripts/collection_membership_inventory.py "
        "--markdown specs/collection-membership/inventory.md` (issue #893). "
        "Do not edit by hand; fix the script's rules or `OVERRIDES` and "
        "regenerate.",
        "",
        "Each site that decides object identity in `flexicon/code/` is "
        "marked **collection** (an identity check on an owning or reference "
        "collection, moving onto `Members`) or **single object** (a "
        "comparison between single objects, or a scan over something that "
        "is not an OS/OC/RS/RC collection; out of scope). **allowlisted** "
        "sites are collection checks kept on purpose, one reason each. "
        "`Kind` is the collection's suffix.",
        "",
        "A loop counts as membership only when it compares the loop "
        "variable's own `.Hvo`; comparing an attribute of each member "
        "(`sense.MorphoSyntaxAnalysisRA.Hvo == msa.Hvo`) is a single-object "
        "check. Spellings: `hvo-compare` (`x.Hvo ==` / `int(x.Hvo) ==`), "
        "`Remove` / `IndexOf` / `Contains` (direct calls), `in` (Python "
        "membership), `helper` / `helper-def` (the private by-HVO helpers "
        "and copies).",
        "",
        "**Not-found behaviour is preserved.** Some OS/OC callers silently "
        "do nothing today when the member is absent (for example "
        "`StratumOperations.Delete`, `AgentOperations.Delete`, "
        "`SemanticDomainOperations.Delete`), where `Members.remove` would "
        "raise. Decision 6 allows only `VariantOperations.Delete` to change, "
        "so those callers keep their behaviour by checking `get()` / "
        "`contains()` before `remove()`.",
        "",
        "## Summary",
        "",
        "```",
        _summary(sites),
        "```",
        "",
    ]
    for folder in FOLDERS + ("rest",):
        rows = [s for s in sites if s.folder == folder]
        if not rows:
            continue
        out += [f"## {folder}", "",
                "| Site | Function | Spelling | Class | Kind | Collection / reason |",
                "|---|---|---|---|---|---|"]
        for s in rows:
            coll = s.collection.replace("|", "\\|")
            out.append(f"| `{s.path}:{s.line}` | `{s.function}` | "
                       f"{s.spelling} | {s.classification} | {s.kind} | "
                       f"`{coll}` |")
        out.append("")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", metavar="OUT")
    parser.add_argument("--remaining", nargs="?", const="ALL",
                        metavar="FOLDER",
                        help="list remaining collection sites (optionally "
                             "for one folder: Lexicon, ..., rest)")
    args = parser.parse_args(argv)
    sites = scan()
    if args.markdown:
        pathlib.Path(args.markdown).write_text(_markdown(sites) + "\n",
                                               encoding="utf-8")
        print(f"[OK] wrote {args.markdown}")
    if args.remaining:
        rows = [s for s in sites if s.classification == "collection" and
                (args.remaining == "ALL" or s.folder == args.remaining)]
        for s in rows:
            print(f"{s.path}:{s.line}  {s.kind}  {s.spelling:<11} "
                  f"{s.function}  {s.source}")
        print(f"[INFO] {len(rows)} collection site(s) remaining")
        return 0
    print(_summary(sites))
    return 0


if __name__ == "__main__":
    sys.exit(main())
