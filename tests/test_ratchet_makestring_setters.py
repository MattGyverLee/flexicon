#
#   test_ratchet_makestring_setters.py
#
#   Offline ratchet: every multistring / ITsString write must hand
#   LCM a TsString built for the writing system being written --
#   never a raw Python str.
#
#   Principle: IMultiString.set_String(ws, value) expects an
#   ITsString carrying that WS's encoding. Passing user text raw
#   (the hourly slices #1646/#1648/#1650/#1652) either throws under
#   pythonnet or stores text with no/wrong WS runs, while sibling
#   setters on the same class already wrapped with
#   TsStringUtils.MakeString(text, wsHandle). No fence enumerated
#   the write sites, so the automation sliced them one setter at a
#   time. This fence enumerates every write shape from source:
#
#   1. set_String rows: the value argument must be MakeString /
#      _MakeTsString output (inline or via a same-function local),
#      a builder GetString(), an ITsString copied via get_String(),
#      or a None clear recorded in _NONE_CLEARS with its reason.
#      When the MakeString WS argument is statically visible it
#      must match the set_String WS argument.
#   2. Bare-shape parity rows: a hasattr(x, "set_String") dispatch
#      (multistring vs bare ITsString, #1654) must have a fallback
#      branch, so the bare shape is written, not crashed on.
#   3. Direct-assignment rows: assigning a raw value to an
#      attribute that elsewhere receives set_String writes (the
#      multistring attribute set is derived from those receivers)
#      must be a same-type copy, MakeString output, or a scalar
#      String field recorded in _SCALAR_ASSIGN with its reason.
#
#   Rows are enumerated from source; no census. Allowlists are
#   stale-checked: an entry that no longer matches a row fails.
#
#   Named residual: whether a same-named attribute on a new class
#   is scalar String or multistring is not statically decidable;
#   seam 3 forces that decision into _SCALAR_ASSIGN with a reason
#   instead of letting it pass unexamined. MakeString of None
#   text (vs "") is a per-setter contract, not fenced here.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

_CODE = pathlib.Path(__file__).resolve().parent.parent / "flexicon" / "code"

# set_String(ws, None) removes the alternative outright -- the LCM
# clear idiom, distinct from MakeString("") which stores an empty
# alternative. Keyed (file, function); stale entries fail.
_NONE_CLEARS = {
    ("FLExProject.py", "LexiconClearField"): "clear every WS alternative",
    ("Lexicon/ExampleOperations.py", "__WriteTranslations"): (
        "drop alternatives absent from the wanted set"
    ),
    ("Lexicon/ExampleOperations.py", "RemoveTranslation"): (
        "remove the translation alternative for one WS"
    ),
    ("System/CustomFieldOperations.py", "ClearValue"): (
        "clear the custom-field alternative for one WS"
    ),
}

# Direct raw assignment to a multistring-named attribute that is a
# scalar String field on this class. Keyed (file, function, attr).
_SCALAR_ASSIGN = {
    ("Lists/OverlayOperations.py", "Create", "Name"): (
        "ICmOverlay.Name is a plain string, not multilingual"
    ),
    ("Lists/OverlayOperations.py", "SetName", "Name"): (
        "ICmOverlay.Name is a plain string, not multilingual"
    ),
    ("Scripture/ScrDraftOperations.py", "Create", "Description"): (
        "IScrDraft.Description is scalar String (live-proven, #352)"
    ),
    ("Scripture/ScrDraftOperations.py", "SetDescription", "Description"): (
        "IScrDraft.Description is scalar String (live-proven, #352)"
    ),
    ("System/CustomFieldOperations.py", "CreateField", "Name"): (
        "FieldDescription.Name is a plain schema string"
    ),
    ("System/StStyleOperations.py", "CopyFromStyle", "Name"): (
        "IStStyle.Name is a plain string"
    ),
    ("System/WritingSystemOperations.py", "Create", "Abbreviation"): (
        "writing-system Abbreviation is a plain string (the tag)"
    ),
    ("System/WritingSystemOperations.py", "Ensure", "Abbreviation"): (
        "writing-system Abbreviation is a plain string (the tag)"
    ),
}

# hasattr set_String dispatch whose fallback is not an else branch
# on the same If (the bare shape is handled by a helper + continue).
_PARITY_EXEMPT = {
    ("BaseOperations.py", "_apply_props_loop"): (
        "bare ITsString shape routed to _apply_single_ts_string"
    ),
}


def _call_name(node):
    func = node.func
    if isinstance(func, ast.Attribute):
        return func.attr
    return getattr(func, "id", "")


def _is_makestring(node):
    return isinstance(node, ast.Call) and (
        "MakeString" in _call_name(node) or "MakeTsString" in _call_name(node)
    )


def _functions(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node


def _locals(fn):
    """name -> (kind, ws_source) for locals holding a built TsString."""
    out = {}
    for node in ast.walk(fn):
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
            continue
        name = _call_name(node.value)
        if "MakeString" in name or "MakeTsString" in name:
            ws = ast.unparse(node.value.args[1]) if len(node.value.args) > 1 else None
            kind = "makestring"
        elif name == "GetString":
            ws, kind = None, "builder"
        elif name == "get_String":
            ws, kind = None, "copy"
        else:
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                out[target.id] = (kind, ws)
    return out


def _rows():
    files = sorted(_CODE.rglob("*.py"))
    trees = {p: ast.parse(p.read_text(errors="replace")) for p in files}

    # Multistring attribute set, derived from set_String receivers.
    ms_attrs = set()
    for tree in trees.values():
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "set_String"
                and isinstance(node.func.value, ast.Attribute)
            ):
                ms_attrs.add(node.func.value.attr)

    rows = []
    for path, tree in trees.items():
        rel = str(path.relative_to(_CODE))
        for fn in _functions(tree):
            locals_ = _locals(fn)
            for node in ast.walk(fn):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "set_String"
                ):
                    rows.append(("set_string", rel, fn.name, node, locals_))
                elif isinstance(node, ast.If) and "set_String" in ast.unparse(node.test):
                    if "hasattr" in ast.unparse(node.test):
                        rows.append(("parity", rel, fn.name, node, locals_))
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if (
                            isinstance(target, ast.Attribute)
                            and target.attr in ms_attrs
                        ):
                            rows.append(
                                ("assign", rel, fn.name, node, locals_)
                            )
                            break
    return rows


_ROWS = _rows()


def _row_id(row):
    kind, rel, fn_name, node, _ = row
    return f"{kind}:{rel}:{fn_name}:{node.lineno}"


@pytest.mark.parametrize("row", _ROWS, ids=_row_id)
def test_multistring_write_is_makestring(row):
    kind, rel, fn_name, node, locals_ = row

    if kind == "parity":
        if (rel, fn_name) in _PARITY_EXEMPT:
            return
        assert node.orelse, (
            f"{rel}:{node.lineno} hasattr set_String dispatch in "
            f"{fn_name} has no bare-ITsString fallback branch"
        )
        return

    if kind == "assign":
        value = node.value
        if isinstance(value, ast.Attribute):  # same-type copy
            return
        if isinstance(value, ast.Constant) and value.value is None:
            return
        if _is_makestring(value):
            return
        if isinstance(value, ast.Name) and value.id in locals_:
            return
        attr = next(
            t.attr for t in node.targets if isinstance(t, ast.Attribute)
        )
        assert (rel, fn_name, attr) in _SCALAR_ASSIGN, (
            f"{rel}:{node.lineno} raw assignment to multistring-named "
            f"attribute {attr} in {fn_name}: wrap with MakeString, or "
            f"record the scalar-String reason in _SCALAR_ASSIGN"
        )
        return

    # set_string
    assert len(node.args) >= 2, f"{rel}:{node.lineno} set_String arity"
    ws_arg, value = node.args[0], node.args[1]
    if isinstance(value, ast.Constant) and value.value is None:
        assert (rel, fn_name) in _NONE_CLEARS, (
            f"{rel}:{node.lineno} set_String None clear in {fn_name} "
            f"not recorded in _NONE_CLEARS"
        )
        return
    if _is_makestring(value):
        if len(value.args) > 1:
            assert ast.unparse(value.args[1]) == ast.unparse(ws_arg), (
                f"{rel}:{node.lineno} MakeString WS does not match "
                f"set_String WS in {fn_name}"
            )
        return
    if isinstance(value, ast.Call) and _call_name(value) in (
        "GetString",
        "get_String",
    ):
        return
    if isinstance(value, ast.Name) and value.id in locals_:
        _, ws = locals_[value.id]
        if ws is not None:
            assert ws == ast.unparse(ws_arg), (
                f"{rel}:{node.lineno} MakeString local {value.id} built "
                f"for {ws}, written to {ast.unparse(ws_arg)} in {fn_name}"
            )
        return
    raise AssertionError(
        f"{rel}:{node.lineno} set_String value {ast.unparse(value)!r} in "
        f"{fn_name} is not MakeString output -- raw text must be wrapped "
        f"with TsStringUtils.MakeString(text, wsHandle)"
    )


def test_allowlists_not_stale():
    none_seen = {
        (rel, fn)
        for kind, rel, fn, node, _ in _ROWS
        if kind == "set_string"
        and len(node.args) >= 2
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value is None
    }
    assert none_seen == set(_NONE_CLEARS), (
        f"_NONE_CLEARS stale: unused={set(_NONE_CLEARS) - none_seen} "
        f"unrecorded={none_seen - set(_NONE_CLEARS)}"
    )

    assign_seen = set()
    for kind, rel, fn, node, locals_ in _ROWS:
        if kind != "assign":
            continue
        value = node.value
        if (
            isinstance(value, ast.Attribute)
            or (isinstance(value, ast.Constant) and value.value is None)
            or _is_makestring(value)
            or (isinstance(value, ast.Name) and value.id in locals_)
        ):
            continue
        attr = next(t.attr for t in node.targets if isinstance(t, ast.Attribute))
        assign_seen.add((rel, fn, attr))
    assert assign_seen == set(_SCALAR_ASSIGN), (
        f"_SCALAR_ASSIGN stale: unused={set(_SCALAR_ASSIGN) - assign_seen} "
        f"unrecorded={assign_seen - set(_SCALAR_ASSIGN)}"
    )

    parity_seen = {
        (rel, fn) for kind, rel, fn, node, _ in _ROWS if kind == "parity"
    }
    assert set(_PARITY_EXEMPT) <= parity_seen, (
        f"_PARITY_EXEMPT stale: {set(_PARITY_EXEMPT) - parity_seen}"
    )
