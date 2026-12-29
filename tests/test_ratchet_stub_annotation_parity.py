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
#   Issue #1601: `sum(1 for _ in iterable)` iterator counts are
#   evidently `int`, same contract as `len()`/`sum` over int elements.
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


def _name_shape(fn, var, seen, cls=None, chain=frozenset()):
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
    params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if fn.args.vararg:
        params.add(fn.args.vararg.arg)
    if fn.args.kwarg:
        params.add(fn.args.kwarg.arg)
    if var in params:
        return None
    shapes = set()
    bound = False
    augassigns = []
    for node in _own_nodes(fn):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var:
                    shape = _shape(fn, node.value, seen | {var}, cls, chain)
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
                shape = _shape(fn, node.value, seen | {var}, cls, chain)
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
        operand = _shape(fn, node.value, seen | {var}, cls, chain)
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

    LCM `*Count` members are int, same contract as a `.Count` read.
    `SenseNumber` is the verified str member (hierarchical numbering
    like "2.1", per LexSenseOperations.GetSenseNumber). Any other
    literal member is not evident from its name alone.
    """
    if prop_name.endswith("Count"):
        return "int"
    return {"SenseNumber": "str"}.get(prop_name)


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
        _shape(runtime_fn, v, frozenset(), cls, chain | {(cls, meth)})
        for v in value_returns
    ]
    if all(shapes) and len({sh[0] for sh in shapes}) == 1:
        may_none = len(returns) != len(value_returns) or any(
            sh[1] for sh in shapes
        )
        return (shapes[0][0], may_none)
    return None


def _shape(fn, value, seen=frozenset(), cls=None, chain=frozenset()):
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
        operand = _shape(fn, value.operand, seen, cls, chain)
        return operand if operand and operand[0] in ("int", "float") else None
    if isinstance(value, ast.Attribute) and value.attr == "Count":
        # LCM collection count (SensesOS.Count, RowsOS.Count, ...):
        # an int by the LCM contract, like len() on a Python container.
        return ("int", False)
    if isinstance(value, ast.BinOp) and isinstance(
        value.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)
    ):
        left = _shape(fn, value.left, seen, cls, chain)
        right = _shape(fn, value.right, seen, cls, chain)
        if left and left[0] == "str" and isinstance(value.op, ast.Mod):
            return ("str", False)
        if left and right:
            if left[0] == "str" and right[0] == "str" and isinstance(
                value.op, ast.Add
            ):
                return ("str", False)
            if left[0] in ("int", "float") and right[0] in ("int", "float"):
                if "float" in (left[0], right[0]) or isinstance(
                    value.op, ast.Div
                ):
                    return ("float", False)
                return ("int", False)
        return None
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        if value.func.id == "sum" and value.args:
            arg = value.args[0]
            if isinstance(arg, (ast.GeneratorExp, ast.ListComp, ast.SetComp)):
                elt = _shape(fn, arg.elt, seen, cls, chain)
                if elt and elt[0] == "int" and not elt[1]:
                    return ("int", False)
        shape = _BUILTIN_SHAPES.get(value.func.id)
        return (shape, False) if shape else None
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
            shape = _reflection_shape(value.args[1].value)
            return (shape, False) if shape else None
        # Pure delegate: `return self.Senses.GetSenseNumber(...)`
        # returns exactly what the target returns, so it inherits
        # the target's family (see _method_shape).
        target_cls = _resolve_receiver(func.value, cls)
        if target_cls is not None:
            return _method_shape(target_cls, func.attr, chain)
        return None
    if isinstance(value, ast.IfExp):
        body = _shape(fn, value.body, seen, cls, chain)
        orelse = _shape(fn, value.orelse, seen, cls, chain)
        if body is not None and orelse is not None and body[0] == orelse[0]:
            return (body[0], body[1] or orelse[1])
        return None
    if isinstance(value, ast.BoolOp):
        shapes = [_shape(fn, v, seen, cls, chain) for v in value.values]
        if all(shapes) and len({sh[0] for sh in shapes}) == 1:
            return (shapes[0][0], any(sh[1] for sh in shapes))
    if isinstance(value, ast.Name):
        return _name_shape(fn, value.id, seen, cls, chain)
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
            runtime_fn, v, frozenset(), class_name, {(class_name, method_name)}
        )
        for v in value_returns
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
