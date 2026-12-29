#
#   test_ratchet_stub_annotation_parity.py
#
#   Class-wide ratchet R5: a .pyi stub annotation must not contradict the
#   statically evident runtime behaviour of the method it describes.
#   R2 (test_ratchet_stub_parity.py) fences method-name parity only; the
#   hourly typing slices (#1559-#1575) each fixed one annotation that R2
#   could not see: `-> None` on a method returning a value, `-> Any` on a
#   method whose every return is a literal/builtin shape, a concrete type
#   on a method that always raises, and instance methods declared without
#   `self`. This ratchet exhausts and fences that class per row:
#
#     * instance/class methods declare self/cls (unless @staticmethod)
#     * `-> None` implies no value-returning `return` in the runtime body
#     * a concrete annotation implies a value return (or an always-raise
#       abstract contract, a generator, or Optional[...])
#     * a body that always raises (final statement, no returns at all)
#       is annotated NoReturn
#     * when every value return has the same statically evident shape
#       (literal, comprehension, builtin constructor/len/sorted,
#       comparison, f-string), the stub names that shape family --
#       Optional[...] when None is also returned
#
#   Evident-precision extension (#1579/#1581/#1583/#1585): the hourly
#   slices that followed R5 each named one shape `_shape` could not see
#   -- unary-signed literals (`return -1`), LCM collection `.Count`
#   reads, arithmetic on evident operands, `str.join`, and a returned
#   local whose every binding in the body is an evident shape
#   (`props = {...}; ...; return props`, the GetSyncableProperties
#   family). Those are now evident too, so `-> Any` on a method whose
#   returns are all one evident shape fails here instead of becoming
#   next hour's slice. Genuinely opaque returns (LCM objects, `.Guid`,
#   dates, dict `.get` values) stay non-evident and may keep `-> Any`.
#
#   Reflection/facade extension (#1590/#1592/#1594/#1596): the next
#   slices each named one delegate `_shape` could not see --
#   `ReflectionHelper.GetProperty(obj, "SenseAnalysesCount")` and
#   facade returns like `return self.Senses.GetSenseNumber(sense)` /
#   `return self.ObjectCountFor(...)`. Those are evident in general,
#   not per literal: a reflection read of an LCM `*Count` member is
#   int (same contract as `.Count`; `SenseNumber` is the verified
#   str member), and a pure delegate return inherits the target
#   method's stub family (or its own evident shape when the target
#   stub is still `-> Any`), resolved through FLExProject's
#   property/attribute -> operations-class wiring. A facade stub
#   that disagrees with the method it delegates to fails here
#   instead of becoming next hour's slice.
#
#   Builtin-forms extension (#1601): the next slice named
#   `sum(1 for ...)` -- a builtin call whose result type Python
#   semantics fix regardless of the iterable. The general forms
#   are evident too: any/all/isinstance/hasattr -> bool,
#   chr/hex/repr/format -> str, ord -> int, iter/enumerate/zip/
#   map/filter/reversed and bare generator expressions ->
#   Iterator, sum/min/max over evident elements, abs/round of an
#   evident number, evident-branch conditionals (including a None
#   branch, which makes the shape Optional), container arithmetic
#   (list+list, str*int, set|set, int**nonneg-int, bit ops),
#   slicing an evident container, methods on an evident receiver
#   (`''.join`-style: split/strip/startswith/copy/...), and a
#   public class constructor call returning that class. A builtin
#   name shadowed by a parameter or local assignment is not
#   treated as the builtin.
#
#   Helper/member extension (#1604-#1624): the next slices each
#   named one private helper or LCM scalar member
#   (`_ReadTsString`, `read_text`, `_GetTypedElements`, `.Hvo`,
#   `ITsString(...).Text`, ...) and hard-coded its name. Names
#   are not evidence, so the general mechanisms are fenced
#   instead: a call to a resolvable package helper (own-class
#   private method incl. bases, `super()`, imported or local
#   module function) inherits the shape its own body returns
#   given the call-site argument shapes -- passthrough helpers
#   (`normalize_text`, `_NormalizeMultiString`) are evident
#   exactly when their argument is, and stay non-evident for
#   opaque arguments. Verified LCM scalar members fence via
#   `_LCM_MEMBER_SHAPES`; `x or ""` coalescing and class
#   constants (`MediaType.UNKNOWN`) are evident too. Deliberate
#   residuals: `concrete(...)` casts and other LCM-object
#   returns (no Python family), `Guid`/System.DateTime members,
#   multiString members, and `dict.get(key, <str default>)`
#   (not evidently str in general -- the two Filter date
#   getters are pinned by verified contract, see
#   `_CONTRACT_SHAPES`).
#
#   Member-classification extension (#1628): the next slice
#   named one more scalar member (`OcmCodes`) the hand-kept
#   `_LCM_MEMBER_SHAPES` table did not classify, and an
#   unclassified member silently passed even behind a wrong
#   stub (`GetOcmCodes -> List[str]` on a str return). The
#   table now carries every verified scalar member the audit
#   found, `getattr(obj, "<literal>", default)` and
#   `ReflectionHelper.GetProperty` literals route through it
#   (a None default makes the shape may-be-None), verified
#   per-method contracts pin the members whose name is not
#   sound in general (`.Id` is a str tag on a writing system
#   and an int field id on a FieldDescription), and the
#   classification fence below collects the attribute leaves
#   of paired-method returns: each must be table-classified,
#   contract-pinned for its method, or a reasoned residual
#   (`_RESIDUAL_MEMBERS`). A new unclassified member in a
#   return now fails here instead of becoming next hour's
#   slice.
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = REPO_ROOT / "flexicon"

# Always-raising base methods whose stub deliberately declares the
# subclass contract instead of NoReturn. Each entry needs a reason; the
# stale-allowlist test below fails if an entry stops applying.
NORETURN_ALLOWLIST = {
    ("BaseOperations", "GetSyncableProperties"): "abstract sync contract; "
    "stub declares the dict subclasses return",
    ("BaseOperations", "CompareTo"): "abstract comparison contract; stub "
    "declares the tuple subclasses return",
}

_BUILTIN_SHAPES = {
    "list": "list",
    "dict": "dict",
    "tuple": "tuple",
    "set": "set",
    "frozenset": "set",
    "str": "str",
    "bool": "bool",
    "int": "int",
    "float": "float",
    "len": "int",
    "sorted": "list",
    # Result type fixed by Python semantics whatever the argument:
    "any": "bool",
    "all": "bool",
    "isinstance": "bool",
    "issubclass": "bool",
    "hasattr": "bool",
    "callable": "bool",
    "chr": "str",
    "hex": "str",
    "oct": "str",
    "bin": "str",
    "repr": "str",
    "format": "str",
    "ord": "int",
    "bytes": "bytes",
    "bytearray": "bytearray",
    "iter": "Iterator",
    "enumerate": "Iterator",
    "zip": "Iterator",
    "map": "Iterator",
    "filter": "Iterator",
    "reversed": "Iterator",
}

# Methods whose result family is fixed when the receiver's family
# is evident: {receiver family: {method: result family}}.
_RECEIVER_METHOD_SHAPES = {
    "str": {
        **dict.fromkeys(
            (
                "strip", "lstrip", "rstrip", "lower", "upper", "title",
                "capitalize", "casefold", "swapcase", "replace", "format",
                "center", "ljust", "rjust", "zfill", "expandtabs",
                "removeprefix", "removesuffix",
            ),
            "str",
        ),
        **dict.fromkeys(("split", "rsplit", "splitlines"), "list"),
        **dict.fromkeys(
            (
                "startswith", "endswith", "isdigit", "isalpha", "isalnum",
                "isspace", "islower", "isupper", "istitle", "isdecimal",
                "isnumeric", "isidentifier", "isprintable",
            ),
            "bool",
        ),
        **dict.fromkeys(("find", "rfind", "index", "rindex", "count"), "int"),
        "encode": "bytes",
    },
    "list": {"copy": "list", "index": "int", "count": "int"},
    "dict": {"copy": "dict"},
    "set": {
        "copy": "set",
        "union": "set",
        "intersection": "set",
        "difference": "set",
        "symmetric_difference": "set",
        "issubset": "bool",
        "issuperset": "bool",
        "isdisjoint": "bool",
    },
    "tuple": {"index": "int", "count": "int"},
}

_HEAD_FAMILIES = {
    "List": "list",
    "Dict": "dict",
    "Tuple": "tuple",
    "Set": "set",
    "FrozenSet": "set",
}


def _classes(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            out[node.name] = {
                item.name: item
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
    return out


def _own_returns(fn):
    """Return values in fn's own body, excluding nested functions."""
    vals = []
    stack = list(fn.body)
    while stack:
        node = stack.pop()
        if isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
        ):
            continue
        if isinstance(node, ast.Return):
            vals.append(node.value)
        stack.extend(ast.iter_child_nodes(node))
    return vals


def _is_none(value):
    return value is None or (
        isinstance(value, ast.Constant) and value.value is None
    )


def _own_nodes(fn):
    """Nodes in fn's own body, excluding nested scopes."""
    stack = list(fn.body)
    while stack:
        node = stack.pop()
        if isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
        ):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _name_shape(fn, var, seen, cls=None, chain=frozenset(), ctx=None, params=None):
    """Shape of a returned local, or None when not evident.

    Evident only when the local is not a parameter and every binding
    of it in the body is an assignment of the same evident shape, with
    no other binding form (for/with/walrus/augassign/import/except/
    unpacking/global). If the return executes, the name was bound by
    one of those assignments -- or raises NameError -- so the shape
    holds; container mutation (`props[k] = v`, `result.append(x)`)
    does not change the container's type.
    """
    if var in seen:
        return None
    if params is not None and var in params:
        return params[var]
    fn_params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if fn.args.vararg:
        fn_params.add(fn.args.vararg.arg)
    if fn.args.kwarg:
        fn_params.add(fn.args.kwarg.arg)
    if var in fn_params:
        return None
    shapes = set()
    bound = False
    augassigns = []
    for node in _own_nodes(fn):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var:
                    shape = _shape(fn, node.value, seen | {var}, cls, chain, ctx, params)
                    if shape is None:
                        return None
                    shapes.add(shape)
                    bound = True
                elif not isinstance(target, (ast.Subscript, ast.Attribute)) and any(
                    isinstance(x, ast.Name) and x.id == var
                    for x in ast.walk(target)
                ):
                    return None  # unpacking bind
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id == var and node.value is not None:
                shape = _shape(fn, node.value, seen | {var}, cls, chain, ctx, params)
                if shape is None:
                    return None
                shapes.add(shape)
                bound = True
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            if node.target.id == var:
                augassigns.append(node)
        elif isinstance(node, (ast.For, ast.AsyncFor)) and any(
            isinstance(x, ast.Name) and x.id == var for x in ast.walk(node.target)
        ):
            return None
        elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name):
            if node.target.id == var:
                return None
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            if any(
                isinstance(x, ast.Name) and x.id == var
                for x in ast.walk(node.optional_vars)
            ):
                return None
        elif isinstance(node, ast.ExceptHandler) and node.name == var:
            return None
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and var in node.names:
            return None
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            if any((a.asname or a.name.split(".")[0]) == var for a in node.names):
                return None
    if not bound or len(shapes) != 1:
        return None
    shape = shapes.pop()
    for node in augassigns:
        # Accumulators keep their shape only under a compatible
        # augmented assignment (`count = 0; count += 1`); anything
        # else (`x += unknown`, `d += ...`) is not evident.
        operand = _shape(fn, node.value, seen | {var}, cls, chain, ctx, params)
        operand = operand[0] if operand else None
        if shape[0] == "int" and operand == "int":
            continue
        if shape[0] == "float" and operand in ("int", "float"):
            continue
        if shape[0] in ("str", "list") and operand == shape[0] and isinstance(
            node.op, ast.Add
        ):
            continue
        return None
    return shape


def _reflection_shape(prop_name):
    """Evident shape of ReflectionHelper.GetProperty(obj, "<literal>").

    A literal naming a verified scalar member routes through
    `_LCM_MEMBER_SHAPES` (so `SenseNumber`, the hierarchical
    numbering string like "2.1" per LexSenseOperations.
    GetSenseNumber, fences exactly like a direct `.SenseNumber`
    read); LCM `*Count` members are int, same contract as a
    `.Count` read. Any other literal member is not evident from
    its name alone.
    """
    member = _LCM_MEMBER_SHAPES.get(prop_name)
    if member is not None:
        return member
    if prop_name.endswith("Count"):
        return ("int", False)
    return None


_DELEGATE_MAPS = None


def _delegate_maps():
    """(rows by (class, method), FLExProject receiver -> class).

    Receiver wiring is read from FLExProject.py source: operations
    instances are assigned `self._sense_ops = LexSenseOperations(self)`
    and exposed through properties (`Senses` returns `self._sense_ops`),
    so `self.Senses.GetSenseNumber(...)`, `self._sense_ops.…`,
    `self.project.Senses.…` (from an operations class) and
    `self.ObjectCountFor(...)` (own class) all resolve to the method
    whose return the caller returns unchanged.
    """
    global _DELEGATE_MAPS
    if _DELEGATE_MAPS is not None:
        return _DELEGATE_MAPS
    by_key = {(cls, meth): module for module, cls, meth in _ROWS}
    tree = ast.parse(
        (PACKAGE / "code" / "FLExProject.py").read_text(encoding="utf-8")
    )
    attr_class, prop_attr = {}, {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Attribute)
            and isinstance(node.targets[0].value, ast.Name)
            and node.targets[0].value.id == "self"
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
        ):
            attr_class[node.targets[0].attr] = node.value.func.id
        if isinstance(node, ast.FunctionDef) and any(
            isinstance(d, ast.Name) and d.id == "property"
            for d in node.decorator_list
        ):
            for sub in ast.walk(node):
                if (
                    isinstance(sub, ast.Return)
                    and isinstance(sub.value, ast.Attribute)
                    and isinstance(sub.value.value, ast.Name)
                    and sub.value.value.id == "self"
                ):
                    prop_attr[node.name] = sub.value.attr
    receiver_class = dict(attr_class)
    for prop, attr in prop_attr.items():
        if attr in attr_class:
            receiver_class[prop] = attr_class[attr]
    _DELEGATE_MAPS = (by_key, receiver_class)
    return _DELEGATE_MAPS


def _resolve_receiver(expr, cls):
    """Class of a delegate-call receiver expression, or None."""
    parts = []
    cur = expr
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if not isinstance(cur, ast.Name) or cur.id != "self":
        return None
    parts.reverse()
    if not parts:
        return cls
    _, receiver_class = _delegate_maps()
    if parts[0] == "project":
        if len(parts) == 1:
            return "FLExProject"
        if len(parts) == 2:
            return receiver_class.get(parts[1])
        return None
    if len(parts) == 1:
        return receiver_class.get(parts[0])
    return None


def _method_shape(cls, meth, chain):
    """(family, may_return_none) for a paired method, or None.

    The target stub's concrete family is the contract a delegate
    inherits (that row's own ratchet check fences it against the
    target runtime); when the target stub is still `-> Any`, fall
    back to the target body's evident shape, recursively.
    """
    if (cls, meth) in chain:
        return None
    by_key, _ = _delegate_maps()
    module = by_key.get((cls, meth))
    if module is None:
        return None
    runtime_fn, stub_fn = _pair(module, cls, meth)
    annotation = _annotation(stub_fn)
    head = _head(annotation)
    if head == "Optional":
        inner = annotation
        for prefix in ("Optional[", "Union["):
            if inner.startswith(prefix):
                inner = inner[len(prefix) :].rstrip("]")
        inner_head = _head(inner)
        return (inner_head, True) if inner_head not in (None, "Any") else None
    if head not in (None, "Any", "NoReturn"):
        return (head, False)
    if head == "NoReturn":
        return None
    returns = _own_returns(runtime_fn)
    value_returns = [v for v in returns if not _is_none(v)]
    if not value_returns:
        return None
    shapes = [
        _shape(
            runtime_fn, v, frozenset(), cls, chain | {(cls, meth)},
            (module, cls),
        )
        for v in value_returns
    ]
    if all(shapes) and len({sh[0] for sh in shapes}) == 1:
        may_none = len(returns) != len(value_returns) or any(
            sh[1] for sh in shapes
        )
        return (shapes[0][0], may_none)
    return None


def _shadowed(fn, name):
    """True when `name` is a parameter or bound anywhere in fn."""
    params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if fn.args.vararg:
        params.add(fn.args.vararg.arg)
    if fn.args.kwarg:
        params.add(fn.args.kwarg.arg)
    if name in params:
        return True
    for node in _own_nodes(fn):
        if isinstance(node, ast.Name) and node.id == name and isinstance(
            node.ctx, ast.Store
        ):
            return True
        if isinstance(node, (ast.Import, ast.ImportFrom)) and any(
            (a.asname or a.name.split(".")[0]) == name for a in node.names
        ):
            return True
    return False


def _element_shape(fn, value, seen, cls, chain, ctx=None, params=None):
    """Evident element family of a comprehension/literal sequence."""
    if isinstance(
        value, (ast.GeneratorExp, ast.ListComp, ast.SetComp)
    ):
        elt = _shape(fn, value.elt, seen, cls, chain, ctx, params)
        return elt[0] if elt and not elt[1] else None
    if isinstance(value, (ast.List, ast.Tuple, ast.Set)) and value.elts:
        shapes = [_shape(fn, e, seen, cls, chain, ctx, params) for e in value.elts]
        if all(shapes) and len({sh[0] for sh in shapes}) == 1:
            return shapes[0][0]
    return None


def _builtin_call_shape(fn, value, seen, cls, chain, ctx=None, params=None):
    """Evident shape of a builtin call, or None."""
    name = value.func.id
    if _shadowed(fn, name):
        return None
    shape = _BUILTIN_SHAPES.get(name)
    if shape:
        return (shape, False)
    if name == "sum" and value.args:
        elt = _element_shape(fn, value.args[0], seen, cls, chain, ctx, params)
        start = (
            _shape(fn, value.args[1], seen, cls, chain, ctx, params)
            if len(value.args) > 1
            else ("int", False)
        )
        if elt in ("int", "float") and start and start[0] in ("int", "float"):
            return ("float" if "float" in (elt, start[0]) else "int", False)
        return None
    if name in ("min", "max") and value.args:
        if len(value.args) == 1:
            elt = _element_shape(fn, value.args[0], seen, cls, chain, ctx, params)
            return (elt, False) if elt else None
        shapes = [_shape(fn, a, seen, cls, chain, ctx, params) for a in value.args]
        if all(shapes) and len({sh[0] for sh in shapes}) == 1:
            return (shapes[0][0], any(sh[1] for sh in shapes))
        return None
    if name == "abs" and value.args:
        operand = _shape(fn, value.args[0], seen, cls, chain, ctx, params)
        return operand if operand and operand[0] in ("int", "float") else None
    if name == "round" and value.args:
        operand = _shape(fn, value.args[0], seen, cls, chain, ctx, params)
        if operand and operand[0] in ("int", "float"):
            # round(x) -> int; round(x, n) keeps x's family.
            return ("int", False) if len(value.args) == 1 else operand
        return None
    # A public class constructor returns that class (namedtuple /
    # wrapper / collection types). Interface-style casts (`ITsString`)
    # and private factories are not evident this way.
    if name[:1].isupper() and not (name.startswith("I") and name[1:2].isupper()):
        return (name, False)
    return None


# LCM scalar members whose Python type is fixed by the LCM contract
# (verified against docstrings/live notes in the Operations bodies,
# same discipline as the original `.Count`). Value is
# (family, may_be_none): a member pythonnet can hand back as None
# fences as Optional[family] unless the body coalesces it
# (`media.InternalPath or ""`). Members whose type is an LCM/.NET
# object with no Python family (`Guid`, `DateCreated`/
# `DateModified` System.DateTime, `*RA`/`*OA`/`*OS` object and
# collection members, multiString members like `Description` --
# scalar String only on IScrDraft, IMultiString elsewhere) are
# deliberately absent: `-> Any` is the honest stub there.
_LCM_MEMBER_SHAPES = {
    "Count": ("int", False),
    "Hvo": ("int", False),
    "HomographNumber": ("int", False),
    "DoNotUseForParsing": ("bool", False),
    "ExcludeAsHeadword": ("bool", False),
    "Text": ("str", False),
    "InterlinearAbbr": ("str", True),
    "LinkedFilesRootDir": ("str", False),
    "InternalPath": ("str", True),
    "CatalogSourceId": ("str", True),
    "AnthroCode": ("str", True),
    "CanonicalNum": ("int", True),
    "DefaultFont": ("str", True),
    "DefaultFontName": ("str", True),
    # Member-classification extension (#1628), each verified
    # against the reflected types in
    # tests/contract/snapshots/liblcm_baseline.json where the
    # member is present there (String/Int32/Boolean as below;
    # `Direction` and `ExtLinkRootDir` are absent from the
    # baseline subset and rest on their Operations bodies:
    # direction is the 0/1 left-to-right code, the external-link
    # root is a filesystem path string). A String member the
    # body coalesces (`domain.OcmCodes or ""`,
    # `index.WritingSystem or ""`) may be None; the rest are
    # value types / always-set strings.
    "OcmCodes": ("str", True),
    "LouwNidaCodes": ("str", True),
    "Direction": ("int", False),
    "SpellingStatus": ("int", False),
    "Human": ("bool", False),
    "ClassName": ("str", False),
    "CurVernWss": ("str", False),
    "CurAnalysisWss": ("str", False),
    "AnalysisWss": ("str", False),
    "BeginOffset": ("int", False),
    "EndOffset": ("int", False),
    "Checksum": ("int", False),
    "Gender": ("int", False),
    "SortSpec": ("int", False),
    "CurrentDepth": ("int", False),
    "Disabled": ("bool", False),
    "IsLabel": ("bool", False),
    "Preposed": ("bool", False),
    "ExtLinkRootDir": ("str", False),
    "ShortName": ("str", False),
    "Version": ("str", True),
    "WritingSystem": ("str", True),
    "SenseNumber": ("str", False),
}

# Verified per-method contracts the shape analysis cannot derive
# soundly in general. Each entry needs a reason; the stale check
# below fails if the method disappears or its stub stops matching.
# `dict.get(key, <str default>)` is NOT evidently str in general
# (the stored value may be anything), and `.Description` is
# IMultiString on most LCM classes -- these three methods are
# pinned by their documented, verified contracts instead of by a
# name-based shape rule that would misfire elsewhere.
_CONTRACT_SHAPES = {
    ("FilterOperations", "GetDateCreated"): (
        "str", False,
        "filter dict stores ISO date strings (docstring contract); "
        "key validated present before the .get",
    ),
    ("FilterOperations", "GetDateModified"): (
        "str", False,
        "filter dict stores ISO date strings (docstring contract); "
        "key validated present before the .get",
    ),
    ("ScrDraftOperations", "GetDescription"): (
        "str", False,
        "IScrDraft.Description is a scalar String, unlike the "
        "IMultiString Description elsewhere (issue #352); body "
        "coalesces None to ''",
    ),
    # Member-classification extension (#1628): members whose
    # name is not sound in general, pinned per method.
    ("WritingSystemOperations", "GetLanguageTag"): (
        "str", False,
        "WritingSystemDefinition.Id is the BCP 47 tag String "
        "(baseline reflected type); `.Id` is an int field id "
        "elsewhere (FieldDescription.Id), so no name rule",
    ),
    ("WritingSystemOperations", "GetDisplayName"): (
        "str", True,
        "WritingSystemDefinition.DisplayLabel/Id are Strings "
        "(baseline reflected types) and either may be unset, "
        "hence the Optional[str] stub; `.Id` is not str in "
        "general",
    ),
    ("CustomFieldOperations", "CreateField"): (
        "int", False,
        "FieldDescription.Id is the int field id CreateField "
        "installs and refuses to return when falsy; `.Id` is a "
        "str tag on WritingSystemDefinition, so no name rule",
    ),
    ("ScrTxtParaOperations", "GetStyleName"): (
        "str", False,
        "StyleRules.Name is the paragraph style name string, "
        "coalesced to '' when unset; `.Name` is IMultiUnicode "
        "on most LCM classes, so no name rule",
    ),
    ("FLExProject", "GetDefaultVernacularWSHandle"): (
        "int", False,
        "the default vernacular writing system's Handle is "
        "the int WS handle (docstring contract); `.Handle` "
        "is not int in general (baseline: IntPtr/String)",
    ),
    ("FLExProject", "GetDefaultAnalysisWSHandle"): (
        "int", False,
        "the default analysis writing system's Handle is "
        "the int WS handle (docstring contract); `.Handle` "
        "is not int in general (baseline: IntPtr/String)",
    ),
    ("AnnotationDefOperations", "GetAnnotationType"): (
        "int", False,
        "ICmAnnotationDefn.AnnotationType is the "
        "CmAnnotationType code, exposed to callers as a plain "
        "int (enum not exposed via pythonnet; 0 when unset)",
    ),
    ("PhonologicalRuleOperations", "IsDisabled"): (
        "bool", False,
        "delegates to PhonologicalRule.is_disabled, which is "
        "bool(IPhSegmentRule.Disabled); the wrapper property "
        "is not a resolvable helper call from here",
    ),
}

# Members a paired-method return may hand back without a Python
# family classification, each with its reason. The classification
# fence at the end of this file collects the attribute leaves of
# paired-method returns (direct, `or`-coalesce operands, IfExp
# branches, locals bound to such, and getattr/GetProperty
# literals): every leaf must be in `_LCM_MEMBER_SHAPES`, an LCM
# `*Count` member (int, the reflection contract), an object /
# collection member by LCM suffix (`*RA`/`*OA`/`*OS`/`*RC` --
# reference/owning atom/sequence/collection, no Python family),
# contract-pinned for its method in `_CONTRACT_SHAPES`, or listed
# here. `self.<attr>` leaves (own properties/operations wiring)
# and `SomeClass.CONSTANT` leaves are Python, not LCM members,
# and are not collected. The stale check below fails if an entry
# stops being collected or enters the table.
_RESIDUAL_MEMBERS = {
    "Guid": "System.Guid object, no Python family; -> Any is "
    "the honest stub",
    "DateCreated": "System.DateTime member, no Python family",
    "DateModified": "System.DateTime member, no Python family",
    "DateOfEvent": "GenDate member, no Python family",
    "DefaultAnalysisWritingSystem": "writing-system object, "
    "not a scalar; callers resolve tag/handle from it",
    "DefaultVernacularWritingSystem": "writing-system object, "
    "not a scalar; callers resolve tag/handle from it",
    "UserWs": "writing-system object stored as the interface "
    "language, not a scalar",
    "Bibliography": "IMultiString member; GetBibliography "
    "returns it only under an isinstance(bib, str) guard, "
    "otherwise via .Text normalization",
}

_PACKAGE_INDEX = None


def _package_index():
    """Classes, top-level functions and imports across the package.

    Helper resolution needs definitions, not names: a private
    helper (`self._ReadTsString(...)`) or imported module function
    (`read_text(...)`) is evident only when its own body returns
    one evident shape given the call-site argument shapes.
    """
    global _PACKAGE_INDEX
    if _PACKAGE_INDEX is not None:
        return _PACKAGE_INDEX
    classes, functions, imports, aliases, trees = {}, {}, {}, {}, {}
    for module in sorted(PACKAGE.rglob("*.py")):
        if "tests" in module.parts:
            continue
        tree = ast.parse(module.read_text(encoding="utf-8"))
        trees[module] = tree
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                classes[node.name] = (module, node)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions[(module, node.name)] = node
        mod_imports, mod_aliases = {}, {}
        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                target = _resolve_import_module(module, node)
                if target is not None:
                    for alias in node.names:
                        mod_imports[alias.asname or alias.name] = (
                            target, alias.name,
                        )
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    target = _dotted_module(alias.name)
                    if target is not None:
                        mod_aliases[alias.asname or alias.name.split(".")[0]] = (
                            target
                        )
        imports[module] = mod_imports
        aliases[module] = mod_aliases
    _PACKAGE_INDEX = (classes, functions, imports, aliases, trees)
    return _PACKAGE_INDEX


def _dotted_module(dotted):
    parts = dotted.split(".")
    if parts[0] != "flexicon":
        return None
    candidate = REPO_ROOT.joinpath(*parts).with_suffix(".py")
    if candidate.exists():
        return candidate
    candidate = REPO_ROOT.joinpath(*parts, "__init__.py")
    return candidate if candidate.exists() else None


def _resolve_import_module(module, node):
    if node.level:
        base = module.parent
        for _ in range(node.level - 1):
            base = base.parent
        parts = node.module.split(".") if node.module else []
        candidate = base.joinpath(*parts).with_suffix(".py") if parts else (
            base / "__init__.py"
        )
        if candidate.exists():
            return candidate
        candidate = base.joinpath(*parts, "__init__.py")
        return candidate if candidate.exists() else None
    return _dotted_module(node.module) if node.module else None


def _class_bases(cls):
    classes, _, _, _, _ = _package_index()
    entry = classes.get(cls)
    if entry is None:
        return []
    bases = []
    for base in entry[1].bases:
        node = base.value if isinstance(base, ast.Subscript) else base
        if isinstance(node, ast.Name) and node.id in classes:
            bases.append(node.id)
    return bases


def _lookup_method(cls, name, seen=frozenset()):
    """(defining class, module, fn) for cls.name incl. bases."""
    if cls is None or cls in seen:
        return None
    classes, _, _, _, _ = _package_index()
    entry = classes.get(cls)
    if entry is None:
        return None
    module, class_def = entry
    for item in class_def.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
            item.name == name
        ):
            return (cls, module, item)
    for base in _class_bases(cls):
        found = _lookup_method(base, name, seen | {cls})
        if found is not None:
            return found
    return None


def _resolve_function(module, name):
    """(module, fn) for a bare name: same-module or imported."""
    _, functions, imports, _, _ = _package_index()
    if (module, name) in functions:
        return (module, functions[(module, name)])
    target = imports.get(module, {}).get(name)
    if target is not None and target in functions:
        return (target[0], functions[target])
    return None


def _callable_shape(module, cls, fn, arg_shapes, kw_shapes, chain, key):
    """Evident shape of a helper call given argument shapes.

    The helper's own returns are analysed with parameter shapes
    substituted from the call site, so a passthrough helper
    (`normalize_text`: `""` or the argument) is evident exactly
    when the argument is, and argument-sensitive helpers stay
    non-evident for opaque arguments. No name is trusted.
    """
    if key in chain:
        return None
    positional = [a.arg for a in fn.args.posonlyargs + fn.args.args]
    if cls is not None and positional:
        positional = positional[1:]  # self/cls
    params = {}
    for name, shape in zip(positional, arg_shapes):
        params[name] = shape
    defaults = fn.args.defaults
    for name, default in zip(positional[len(positional) - len(defaults):],
                             defaults):
        params.setdefault(
            name, _shape(fn, default, frozenset(), cls, chain, (module, cls))
        )
    for arg, default in zip(fn.args.kwonlyargs, fn.args.kw_defaults):
        if default is not None:
            params[arg.arg] = _shape(
                fn, default, frozenset(), cls, chain, (module, cls)
            )
    params.update(kw_shapes)
    if any(
        isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)
    ):
        return ("Iterator", False)
    returns = _own_returns(fn)
    value_returns = [v for v in returns if not _is_none(v)]
    if not value_returns:
        return ("None", False) if returns else None
    shapes = [
        _shape(fn, v, frozenset(), cls, chain | {key}, (module, cls), params)
        for v in value_returns
    ]
    if all(shapes) and len({sh[0] for sh in shapes}) == 1:
        may_none = len(returns) != len(value_returns) or any(
            sh[1] for sh in shapes
        )
        return (shapes[0][0], may_none)
    return None


def _helper_call_shape(fn, value, seen, cls, chain, ctx, params):
    """Shape of a call to a resolvable package helper, or None."""
    if ctx is None:
        return None
    module = ctx[0]
    if any(isinstance(a, ast.Starred) for a in value.args) or any(
        kw.arg is None for kw in value.keywords
    ):
        return None
    arg_shapes = [
        _shape(fn, a, seen, cls, chain, ctx, params) for a in value.args
    ]
    kw_shapes = {
        kw.arg: _shape(fn, kw.value, seen, cls, chain, ctx, params)
        for kw in value.keywords
    }
    func = value.func
    if isinstance(func, ast.Name):
        if _shadowed(fn, func.id):
            return None
        resolved = _resolve_function(module, func.id)
        if resolved is None:
            return None
        target_module, target_fn = resolved
        return _callable_shape(
            target_module, None, target_fn, arg_shapes, kw_shapes,
            chain, ("fn", target_module, func.id),
        )
    if not isinstance(func, ast.Attribute):
        return None
    receiver = func.value
    # self._helper(...) / self.public(...): own class incl. bases.
    if isinstance(receiver, ast.Name) and receiver.id == "self":
        found = _lookup_method(cls, func.attr)
        if found is None:
            return None
        defining_cls, target_module, target_fn = found
        return _callable_shape(
            target_module, defining_cls, target_fn, arg_shapes,
            kw_shapes, chain, (defining_cls, func.attr),
        )
    # super().Method(...)
    if (
        isinstance(receiver, ast.Call)
        and isinstance(receiver.func, ast.Name)
        and receiver.func.id == "super"
    ):
        for base in _class_bases(cls):
            found = _lookup_method(base, func.attr)
            if found is not None:
                defining_cls, target_module, target_fn = found
                return _callable_shape(
                    target_module, defining_cls, target_fn, arg_shapes,
                    kw_shapes, chain, (defining_cls, func.attr),
                )
        return None
    # module_alias.function(...)
    if isinstance(receiver, ast.Name):
        _, functions, _, aliases, _ = _package_index()
        target_module = aliases.get(module, {}).get(receiver.id)
        if target_module is not None and (
            (target_module, func.attr) in functions
        ):
            return _callable_shape(
                target_module, None, functions[(target_module, func.attr)],
                arg_shapes, kw_shapes, chain,
                ("fn", target_module, func.attr),
            )
    return None


def _class_constant_shape(value):
    """Shape of `SomeClass.CONSTANT` from its assignment, or None."""
    if not (
        isinstance(value, ast.Attribute)
        and isinstance(value.value, ast.Name)
    ):
        return None
    classes, _, _, _, _ = _package_index()
    entry = classes.get(value.value.id)
    if entry is None:
        return None
    for item in entry[1].body:
        targets = []
        if isinstance(item, ast.Assign):
            targets = item.targets
            assigned = item.value
        elif isinstance(item, ast.AnnAssign) and item.value is not None:
            targets = [item.target]
            assigned = item.value
        else:
            continue
        if any(
            isinstance(t, ast.Name) and t.id == value.attr for t in targets
        ):
            return _shape(_EMPTY_FN, assigned)
    return None


class _EmptyFn:
    body = []
    args = ast.arguments(
        posonlyargs=[], args=[], vararg=None, kwonlyargs=[],
        kw_defaults=[], kwarg=None, defaults=[],
    )


_EMPTY_FN = _EmptyFn()


def _shape(fn, value, seen=frozenset(), cls=None, chain=frozenset(), ctx=None, params=None):
    """Statically evident return shape, or None when not evident.

    Returns (family, may_return_none). Deliberately conservative:
    `a or b` is only evident when every operand is, because BoolOp
    returns an operand, not a bool.
    """
    if isinstance(value, ast.Dict):
        return ("dict", False)
    if isinstance(value, (ast.List, ast.ListComp)):
        return ("list", False)
    if isinstance(value, ast.Tuple):
        return ("tuple", False)
    if isinstance(value, (ast.Set, ast.SetComp)):
        return ("set", False)
    if isinstance(value, ast.DictComp):
        return ("dict", False)
    if isinstance(value, ast.GeneratorExp):
        return ("Iterator", False)
    if isinstance(value, ast.Await):
        return _shape(fn, value.value, seen, cls, chain, ctx, params)
    if isinstance(value, ast.Subscript) and isinstance(value.slice, ast.Slice):
        container = _shape(fn, value.value, seen, cls, chain, ctx, params)
        if container and container[0] in ("str", "list", "tuple", "bytes"):
            return container
        return None
    if isinstance(value, ast.Constant):
        if isinstance(value.value, bool):
            return ("bool", False)
        if isinstance(value.value, int):
            return ("int", False)
        if isinstance(value.value, str):
            return ("str", False)
        if isinstance(value.value, float):
            return ("float", False)
        return None
    if isinstance(value, ast.JoinedStr):
        return ("str", False)
    if isinstance(value, ast.Compare):
        return ("bool", False)
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.Not):
        return ("bool", False)
    if isinstance(value, ast.UnaryOp) and isinstance(
        value.op, (ast.UAdd, ast.USub)
    ):
        operand = _shape(fn, value.operand, seen, cls, chain, ctx, params)
        return operand if operand and operand[0] in ("int", "float") else None
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.Invert):
        operand = _shape(fn, value.operand, seen, cls, chain, ctx, params)
        return ("int", False) if operand and operand[0] == "int" else None
    if isinstance(value, ast.Attribute):
        member = _LCM_MEMBER_SHAPES.get(value.attr)
        if member is not None:
            return member
        constant = _class_constant_shape(value)
        if constant is not None:
            return constant
    if isinstance(value, ast.BinOp) and isinstance(
        value.op,
        (
            ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
            ast.Pow, ast.BitOr, ast.BitAnd, ast.BitXor, ast.LShift,
            ast.RShift,
        ),
    ):
        left = _shape(fn, value.left, seen, cls, chain, ctx, params)
        right = _shape(fn, value.right, seen, cls, chain, ctx, params)
        if left and left[0] == "str" and isinstance(value.op, ast.Mod):
            return ("str", False)
        if left and right:
            if left[0] == right[0] and isinstance(value.op, ast.Add) and (
                left[0] in ("str", "list", "tuple", "bytes")
            ):
                return (left[0], False)
            if isinstance(value.op, ast.Mult) and {left[0], right[0]} in (
                {"str", "int"}, {"list", "int"}, {"tuple", "int"},
            ):
                return (left[0] if right[0] == "int" else right[0], False)
            if left[0] == right[0] == "set" and isinstance(
                value.op, (ast.BitOr, ast.BitAnd, ast.BitXor, ast.Sub)
            ):
                return ("set", False)
            if left[0] in ("int", "float") and right[0] in ("int", "float"):
                if isinstance(
                    value.op, (ast.BitOr, ast.BitAnd, ast.BitXor,
                               ast.LShift, ast.RShift)
                ):
                    return ("int", False) if left[0] == right[0] == "int" else None
                if isinstance(value.op, ast.Pow):
                    # int ** negative int is float; only a non-negative
                    # literal exponent keeps an int base int.
                    if "float" in (left[0], right[0]):
                        return ("float", False)
                    exp = value.right
                    if isinstance(exp, ast.Constant) and isinstance(
                        exp.value, int
                    ) and exp.value >= 0:
                        return ("int", False)
                    return None
                if "float" in (left[0], right[0]) or isinstance(
                    value.op, ast.Div
                ):
                    return ("float", False)
                return ("int", False)
        return None
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        if (
            value.func.id == "getattr"
            and not _shadowed(fn, "getattr")
            and len(value.args) >= 2
            and isinstance(value.args[1], ast.Constant)
            and isinstance(value.args[1].value, str)
        ):
            # getattr(obj, "<literal>", default) reads the same
            # member as obj.<literal>, so it routes through the
            # same table. A None default makes the shape
            # may-be-None (`getattr(feature, "ClassName", None)`
            # is Optional[str], which is what fences
            # GetFeatureType); a same-family default leaves the
            # member's own may-be-None (the default only fires
            # when the member is absent, not when it is None);
            # any other default is not evident.
            member = _LCM_MEMBER_SHAPES.get(value.args[1].value)
            if member is None:
                return None
            if len(value.args) == 2:
                return member
            if _is_none(value.args[2]):
                return (member[0], True)
            default = _shape(
                fn, value.args[2], seen, cls, chain, ctx, params
            )
            if default is not None and default[0] == member[0]:
                return (member[0], member[1] or default[1])
            return None
        helper = _helper_call_shape(fn, value, seen, cls, chain, ctx, params)
        if helper is not None:
            return helper
        return _builtin_call_shape(fn, value, seen, cls, chain, ctx, params)
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
        func = value.func
        # str.join always returns str, whatever the receiver expression.
        if func.attr == "join":
            return ("str", False)
        # ReflectionHelper.GetProperty(obj, "<literal>") reads an LCM
        # member whose type the literal name can make evident.
        if (
            func.attr == "GetProperty"
            and isinstance(func.value, ast.Name)
            and func.value.id == "ReflectionHelper"
            and len(value.args) >= 2
            and isinstance(value.args[1], ast.Constant)
            and isinstance(value.args[1].value, str)
        ):
            return _reflection_shape(value.args[1].value)
        # Pure delegate: `return self.Senses.GetSenseNumber(...)`
        # returns exactly what the target returns, so it inherits
        # the target's family (see _method_shape).
        target_cls = _resolve_receiver(func.value, cls)
        if target_cls is not None:
            delegate = _method_shape(target_cls, func.attr, chain)
            if delegate is not None:
                return delegate
        helper = _helper_call_shape(fn, value, seen, cls, chain, ctx, params)
        if helper is not None:
            return helper
        # Method on an evident receiver: `''.join`-style, the
        # receiver family fixes the result family.
        receiver = _shape(fn, func.value, seen, cls, chain, ctx, params)
        if receiver:
            result = _RECEIVER_METHOD_SHAPES.get(receiver[0], {}).get(func.attr)
            if result:
                return (result, False)
        return None
    if isinstance(value, ast.IfExp):
        if _is_none(value.body) or _is_none(value.orelse):
            branch = value.orelse if _is_none(value.body) else value.body
            shape = _shape(fn, branch, seen, cls, chain, ctx, params)
            return (shape[0], True) if shape else None
        body = _shape(fn, value.body, seen, cls, chain, ctx, params)
        orelse = _shape(fn, value.orelse, seen, cls, chain, ctx, params)
        if body is not None and orelse is not None and body[0] == orelse[0]:
            return (body[0], body[1] or orelse[1])
        return None
    if isinstance(value, ast.BoolOp):
        # `a or b` returns an operand: evident when every operand is
        # the same family; a non-None final operand coalesces away
        # an earlier operand's None (`x or ""` is str, not
        # Optional[str]). A None literal operand contributes only
        # may-be-None.
        shapes = []
        for v in value.values:
            if _is_none(v):
                shapes.append((None, True))
            else:
                shapes.append(_shape(fn, v, seen, cls, chain, ctx, params))
        families = {sh[0] for sh in shapes if sh and sh[0] is not None}
        if all(shapes) and len(families) == 1:
            return (families.pop(), shapes[-1][1])
    if isinstance(value, ast.Name):
        if params is not None and value.id in params:
            return params[value.id]
        return _name_shape(fn, value.id, seen, cls, chain, ctx, params)
    return None


def _annotation(fn):
    return ast.unparse(fn.returns) if fn.returns is not None else None


def _head(annotation):
    if annotation is None:
        return None
    text = annotation.strip()
    if text.startswith(("Optional[", "Union[")):
        return "Optional"
    base = text.split("[")[0].split("|")[0].strip()
    return _HEAD_FAMILIES.get(base, base)


def _always_raises(fn):
    body = [
        stmt
        for stmt in fn.body
        if not (
            isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
        )
    ]
    return bool(body) and isinstance(body[-1], ast.Raise) and not _own_returns(fn)


def _rows():
    """(module, class, method) for every stub/runtime paired method."""
    rows = []
    for module in sorted(PACKAGE.rglob("*.py")):
        if module.name == "__init__.py" or "tests" in module.parts:
            continue
        stub = module.with_suffix(".pyi")
        if not stub.exists():
            continue
        runtime_classes = _classes(module)
        stub_classes = _classes(stub)
        for class_name, methods in runtime_classes.items():
            if class_name not in stub_classes:
                continue
            for method_name in methods:
                if method_name in stub_classes[class_name]:
                    rows.append((module, class_name, method_name))
    return rows


_ROWS = _rows()
_CACHE = {}


def _pair(module, class_name, method_name):
    if module not in _CACHE:
        _CACHE[module] = (_classes(module), _classes(module.with_suffix(".pyi")))
    runtime_classes, stub_classes = _CACHE[module]
    return runtime_classes[class_name][method_name], stub_classes[class_name][method_name]


@pytest.mark.parametrize(
    "module,class_name,method_name",
    _ROWS,
    ids=[f"{m.relative_to(REPO_ROOT)}:{c}.{n}" for m, c, n in _ROWS],
)
def test_stub_annotation_matches_runtime(module, class_name, method_name):
    runtime_fn, stub_fn = _pair(module, class_name, method_name)
    where = f"{module.relative_to(REPO_ROOT)}:{class_name}.{method_name}"
    stub_rel = module.with_suffix(".pyi").relative_to(REPO_ROOT)
    annotation = _annotation(stub_fn)
    assert annotation is not None, (
        f"{where} stub in {stub_rel} has no return annotation; add one "
        "matching the runtime behaviour"
    )
    head = _head(annotation)

    decorators = [ast.unparse(d) for d in runtime_fn.decorator_list] + [
        ast.unparse(d) for d in stub_fn.decorator_list
    ]
    if not any("staticmethod" in d for d in decorators):
        expected = (
            "cls" if any("classmethod" in d for d in decorators) else "self"
        )
        args = stub_fn.args.posonlyargs + stub_fn.args.args
        assert args and args[0].arg == expected, (
            f"{where} stub in {stub_rel} must declare {expected} as its "
            "first parameter (instance methods without it misbind every "
            "argument for type checkers)"
        )

    returns = _own_returns(runtime_fn)
    value_returns = [v for v in returns if not _is_none(v)]
    none_returns = len(returns) - len(value_returns)
    shapes = [
        _shape(
            runtime_fn, v, frozenset(), class_name,
            {(class_name, method_name)}, (module, class_name),
        )
        for v in value_returns
    ]
    contract = _CONTRACT_SHAPES.get((class_name, method_name))
    if contract is not None:
        shapes = [(contract[0], contract[1])] * len(value_returns)
    if any("wrap_enumerable" in d for d in decorators):
        # @wrap_enumerable (GetAll contract) wraps a raw iterator
        # result in EnumerableWrapper at call time; lists and
        # SmartCollections pass through untouched.
        shapes = [
            ("EnumerableWrapper", sh[1]) if sh and sh[0] == "Iterator" else sh
            for sh in shapes
        ]
    if shapes and all(sh == ("None", False) for sh in shapes):
        # Every return delegates to a -> None method: that is a
        # None return wearing a call, not a value return, and the
        # stub must say so instead of hiding behind Any.
        assert head == "None", (
            f"{where} every runtime return delegates to a -> None "
            f"method but stub in {stub_rel} annotates -> {annotation}; "
            "annotate -> None"
        )
        none_returns += len(value_returns)
        value_returns = []
        shapes = []
    always_raises = _always_raises(runtime_fn)
    is_generator = any(
        isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(runtime_fn)
    )

    if always_raises and (class_name, method_name) not in NORETURN_ALLOWLIST:
        assert head == "NoReturn", (
            f"{where} always raises but stub in {stub_rel} annotates "
            f"-> {annotation}; annotate NoReturn (or allowlist the "
            "subclass contract in tests/test_ratchet_stub_annotation_parity.py)"
        )
    if head == "NoReturn":
        assert not returns, (
            f"{where} stub annotates NoReturn but the runtime body "
            "returns; fix the truthful side"
        )
    if head == "None":
        assert not value_returns, (
            f"{where} stub annotates -> None but the runtime body "
            f"returns a value ({ast.unparse(value_returns[0])[:60]}); "
            f"annotate the real return type in {stub_rel}"
        )
    if head not in ("Any", "None", "NoReturn", "Optional"):
        assert value_returns or always_raises or is_generator, (
            f"{where} stub annotates -> {annotation} but the runtime "
            "body never returns a value; fix the truthful side"
        )

    if value_returns and not is_generator:
        if all(shapes) and len({sh[0] for sh in shapes}) == 1:
            shape = shapes[0][0]
            if none_returns or any(sh[1] for sh in shapes):
                # Optional[...] must name the shape too: Optional[Any]
                # is the same imprecision as -> Any with a None mixed in.
                inner = annotation
                for prefix in ("Optional[", "Union["):
                    if inner.startswith(prefix):
                        inner = inner[len(prefix) :].rstrip("]")
                ok = _head(inner) == shape or (
                    head == shape and "None" in annotation
                )
            else:
                ok = head == shape or (shape == "bool" and head == "int")
            assert ok, (
                f"{where} every runtime return is evidently {shape}"
                f"{' or None' if none_returns else ''} but stub in "
                f"{stub_rel} annotates -> {annotation}; name the "
                f"{shape} family instead of Any/None/a wrong concrete type"
            )


@pytest.mark.parametrize(
    "class_name,method_name", sorted(NORETURN_ALLOWLIST)
)
def test_noreturn_allowlist_entry_is_not_stale(class_name, method_name):
    assert NORETURN_ALLOWLIST[(class_name, method_name)].strip(), (
        f"allowlist entry {class_name}.{method_name} needs a reason"
    )
    matches = [
        (m, c, n) for m, c, n in _ROWS if c == class_name and n == method_name
    ]
    assert matches, (
        f"allowlisted {class_name}.{method_name} no longer exists; remove "
        "it from NORETURN_ALLOWLIST in "
        "tests/test_ratchet_stub_annotation_parity.py"
    )
    module, _, _ = matches[0]
    runtime_fn, stub_fn = _pair(module, class_name, method_name)
    assert _always_raises(runtime_fn) and _head(_annotation(stub_fn)) != "NoReturn", (
        f"allowlisted {class_name}.{method_name} no longer always raises "
        "behind a non-NoReturn stub; remove it from NORETURN_ALLOWLIST in "
        "tests/test_ratchet_stub_annotation_parity.py"
    )


@pytest.mark.parametrize(
    "class_name,method_name", sorted(_CONTRACT_SHAPES)
)
def test_contract_shape_entry_is_not_stale(class_name, method_name):
    family, may_none, reason = _CONTRACT_SHAPES[(class_name, method_name)]
    assert reason.strip(), (
        f"contract entry {class_name}.{method_name} needs a reason"
    )
    matches = [
        (m, c, n) for m, c, n in _ROWS if c == class_name and n == method_name
    ]
    assert matches, (
        f"contract entry {class_name}.{method_name} no longer exists; "
        "remove it from _CONTRACT_SHAPES in "
        "tests/test_ratchet_stub_annotation_parity.py"
    )
    _, stub_fn = _pair(matches[0][0], class_name, method_name)
    annotation = _annotation(stub_fn)
    inner = annotation
    for prefix in ("Optional[", "Union["):
        if inner.startswith(prefix):
            inner = inner[len(prefix) :].rstrip("]")
    # Optional[X] spells may-be-None without naming None.
    annotation_may_none = annotation.startswith("Optional[") or (
        "None" in annotation
    )
    assert _head(inner) == family and annotation_may_none == may_none, (
        f"contract entry {class_name}.{method_name} expects "
        f"{'Optional[' + family + ']' if may_none else family} but stub "
        f"annotates -> {annotation}; fix the truthful side"
    )


_MEMBER_LEAF_CACHE = None


def _return_member_leaves(fn, expr, seen=frozenset()):
    """LCM member names a return expression hands back directly.

    Scope: a direct attribute leaf (`return rule.Disabled`, the
    outermost attribute only), `or`-coalesce operands
    (`return domain.OcmCodes or ""`), IfExp branches, a local
    bound to any of those (`ocm = domain.OcmCodes or ""; return
    ocm`, every binding collected), and `getattr(obj, "<literal>",
    ...)` / `ReflectionHelper.GetProperty(obj, "<literal>")`
    literals. Anything else (calls, containers, subscripts,
    arithmetic) is not a member leaf: its shape is the shape
    analysis's business, not the classification fence's.
    `self.<attr>` (own property / operations wiring) and
    `SomeClass.CONSTANT` leaves are Python, not LCM members.
    """
    if isinstance(expr, ast.Attribute):
        if isinstance(expr.value, ast.Name):
            if expr.value.id == "self":
                return []
            classes, _, _, _, _ = _package_index()
            if expr.value.id in classes:
                return []
        return [expr.attr]
    if isinstance(expr, ast.BoolOp) and isinstance(expr.op, ast.Or):
        leaves = []
        for operand in expr.values:
            leaves.extend(_return_member_leaves(fn, operand, seen))
        return leaves
    if isinstance(expr, ast.IfExp):
        return _return_member_leaves(fn, expr.body, seen) + (
            _return_member_leaves(fn, expr.orelse, seen)
        )
    if isinstance(expr, ast.Name):
        if expr.id in seen:
            return []
        leaves = []
        for node in _own_nodes(fn):
            bound = None
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == expr.id
                for target in node.targets
            ):
                bound = node.value
            elif (
                isinstance(node, ast.AnnAssign)
                and isinstance(node.target, ast.Name)
                and node.target.id == expr.id
                and node.value is not None
            ):
                bound = node.value
            if bound is not None:
                leaves.extend(
                    _return_member_leaves(fn, bound, seen | {expr.id})
                )
        return leaves
    if isinstance(expr, ast.Call):
        func = expr.func
        if (
            isinstance(func, ast.Name)
            and func.id == "getattr"
            and len(expr.args) >= 2
            and isinstance(expr.args[1], ast.Constant)
            and isinstance(expr.args[1].value, str)
        ):
            return [expr.args[1].value]
        if (
            isinstance(func, ast.Attribute)
            and func.attr == "GetProperty"
            and isinstance(func.value, ast.Name)
            and func.value.id == "ReflectionHelper"
            and len(expr.args) >= 2
            and isinstance(expr.args[1], ast.Constant)
            and isinstance(expr.args[1].value, str)
        ):
            return [expr.args[1].value]
    return []


def _collected_member_leaves():
    """{(class, method): {member, ...}} over every paired row."""
    global _MEMBER_LEAF_CACHE
    if _MEMBER_LEAF_CACHE is None:
        collected = {}
        for module, class_name, method_name in _ROWS:
            runtime_fn, _ = _pair(module, class_name, method_name)
            members = set()
            for value in _own_returns(runtime_fn):
                if value is not None:
                    members.update(_return_member_leaves(runtime_fn, value))
            if members:
                collected[(class_name, method_name)] = members
        _MEMBER_LEAF_CACHE = collected
    return _MEMBER_LEAF_CACHE


def _member_is_classified(class_name, method_name, member):
    if member in _LCM_MEMBER_SHAPES or member in _RESIDUAL_MEMBERS:
        return True
    if (class_name, method_name) in _CONTRACT_SHAPES:
        return True
    # LCM `*Count` members are int (the reflection contract);
    # `*RA`/`*OA`/`*OS`/`*RC` members are reference/owning
    # atoms, sequences and collections -- LCM objects with no
    # Python family, honestly `-> Any`.
    if member.endswith("Count"):
        return True
    return len(member) > 2 and member[-2:] in ("RA", "OA", "OS", "RC")


def test_every_returned_member_is_classified():
    unclassified = sorted(
        f"{class_name}.{method_name} returns .{member}"
        for (class_name, method_name), members in (
            _collected_member_leaves().items()
        )
        for member in members
        if not _member_is_classified(class_name, method_name, member)
    )
    assert not unclassified, (
        "unclassified LCM member(s) in paired-method returns; "
        "classify each in _LCM_MEMBER_SHAPES (verified scalar), "
        "_CONTRACT_SHAPES (per-method contract), or "
        "_RESIDUAL_MEMBERS (reasoned residual) in "
        "tests/test_ratchet_stub_annotation_parity.py:\n"
        + "\n".join(unclassified)
    )


@pytest.mark.parametrize("member", sorted(_RESIDUAL_MEMBERS))
def test_residual_member_entry_is_not_stale(member):
    assert _RESIDUAL_MEMBERS[member].strip(), (
        f"residual entry {member} needs a reason"
    )
    assert member not in _LCM_MEMBER_SHAPES, (
        f"residual entry {member} is now classified in "
        "_LCM_MEMBER_SHAPES; remove it from _RESIDUAL_MEMBERS in "
        "tests/test_ratchet_stub_annotation_parity.py"
    )
    collected = {
        name
        for members in _collected_member_leaves().values()
        for name in members
    }
    assert member in collected, (
        f"residual entry {member} is no longer collected from any "
        "paired-method return; remove it from _RESIDUAL_MEMBERS in "
        "tests/test_ratchet_stub_annotation_parity.py"
    )
