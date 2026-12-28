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
#   reads, `self.ObjectCountFor` / `self.LexEntry.GetSenseCount`
#   facade delegates that return LCM counts (#1594), arithmetic on
#   evident operands, `str.join`, and a returned local whose every
#   binding in the body is an evident shape (`props = {...}; ...;
#   return props`, the GetSyncableProperties family). Those are now
#   evident too, so `-> Any` on a method whose
#   returns are all one evident shape fails here instead of becoming
#   next hour's slice. Genuinely opaque returns (LCM objects, `.Guid`,
#   dates, dict `.get` values) stay non-evident and may keep `-> Any`.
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


def _name_shape(fn, var, seen):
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
                    shape = _shape(fn, node.value, seen | {var})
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
                shape = _shape(fn, node.value, seen | {var})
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
        operand = _shape(fn, node.value, seen | {var})
        if shape == "int" and operand == "int":
            continue
        if shape == "float" and operand in ("int", "float"):
            continue
        if shape in ("str", "list") and operand == shape and isinstance(
            node.op, ast.Add
        ):
            continue
        return None
    return shape


def _shape(fn, value, seen=frozenset()):
    """Statically evident return shape, or None when not evident.

    Deliberately conservative: `a or b` is only evident when every
    operand is, because BoolOp returns an operand, not a bool.
    """
    if isinstance(value, ast.Dict):
        return "dict"
    if isinstance(value, (ast.List, ast.ListComp)):
        return "list"
    if isinstance(value, ast.Tuple):
        return "tuple"
    if isinstance(value, (ast.Set, ast.SetComp)):
        return "set"
    if isinstance(value, ast.DictComp):
        return "dict"
    if isinstance(value, ast.Constant):
        if isinstance(value.value, bool):
            return "bool"
        if isinstance(value.value, int):
            return "int"
        if isinstance(value.value, str):
            return "str"
        if isinstance(value.value, float):
            return "float"
        return None
    if isinstance(value, ast.JoinedStr):
        return "str"
    if isinstance(value, ast.Compare):
        return "bool"
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.Not):
        return "bool"
    if isinstance(value, ast.UnaryOp) and isinstance(
        value.op, (ast.UAdd, ast.USub)
    ):
        operand = _shape(fn, value.operand, seen)
        return operand if operand in ("int", "float") else None
    if isinstance(value, ast.Attribute) and value.attr == "Count":
        # LCM collection count (SensesOS.Count, RowsOS.Count, ...):
        # an int by the LCM contract, like len() on a Python container.
        return "int"
    if isinstance(value, ast.BinOp) and isinstance(
        value.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)
    ):
        left, right = _shape(fn, value.left, seen), _shape(fn, value.right, seen)
        if left == "str" and isinstance(value.op, ast.Mod):
            return "str"
        if left and right:
            if left == "str" and right == "str" and isinstance(value.op, ast.Add):
                return "str"
            if left in ("int", "float") and right in ("int", "float"):
                if "float" in (left, right) or isinstance(value.op, ast.Div):
                    return "float"
                return "int"
        return None
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        return _BUILTIN_SHAPES.get(value.func.id)
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
        func = value.func
        # str.join always returns str, whatever the receiver expression.
        if func.attr == "join":
            return "str"
        # self.ObjectCountFor(...) delegates to repo.Count (#1594).
        if (
            func.attr == "ObjectCountFor"
            and isinstance(func.value, ast.Name)
            and func.value.id == "self"
        ):
            return "int"
        # self.LexEntry.GetSenseCount(...) delegates to SensesOS.Count (#1594).
        if (
            func.attr == "GetSenseCount"
            and isinstance(func.value, ast.Attribute)
            and func.value.attr == "LexEntry"
            and isinstance(func.value.value, ast.Name)
            and func.value.value.id == "self"
        ):
            return "int"
        return None
    if isinstance(value, ast.IfExp):
        body, orelse = _shape(fn, value.body, seen), _shape(fn, value.orelse, seen)
        return body if body is not None and body == orelse else None
    if isinstance(value, ast.BoolOp):
        shapes = [_shape(fn, v, seen) for v in value.values]
        if all(shapes) and len(set(shapes)) == 1:
            return shapes[0]
    if isinstance(value, ast.Name):
        return _name_shape(fn, value.id, seen)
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
        shapes = [_shape(runtime_fn, v) for v in value_returns]
        if all(shapes) and len(set(shapes)) == 1:
            shape = shapes[0]
            if none_returns:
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
