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


def _shape(value):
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
        return _shape(value.operand)
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        return _BUILTIN_SHAPES.get(value.func.id)
    if isinstance(value, ast.IfExp):
        body, orelse = _shape(value.body), _shape(value.orelse)
        return body if body is not None and body == orelse else None
    if isinstance(value, ast.BoolOp):
        shapes = [_shape(v) for v in value.values]
        if all(shapes) and len(set(shapes)) == 1:
            return shapes[0]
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
        shapes = [_shape(v) for v in value_returns]
        if all(shapes) and len(set(shapes)) == 1:
            shape = shapes[0]
            if none_returns:
                ok = head == "Optional"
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
