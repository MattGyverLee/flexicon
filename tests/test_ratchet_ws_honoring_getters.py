#
#   test_ratchet_ws_honoring_getters.py
#
#   Offline ratchet: a writing-system parameter must be honored,
#   never silently ignored or replaced by a default WS.
#
#   Principle: a getter/setter taking ws/wsHandle promises the
#   caller that alternative. The hourly slices #1657-#1689 each
#   fixed one site where that promise was broken (bare ITsString
#   read without comparing the run WS, wrong default resolver,
#   BookAnnotationsOS container missed). No fence enumerated the
#   universe, so the automation sliced one getter at a time.
#
#   Seams enumerated from source, per-row, no census:
#
#   1. WS-parameter rows: every function in flexicon/code with a
#      ws/wsHandle/ws_handle parameter must reference it in the
#      body, or be recorded in _WS_IGNORED with the reason the
#      field has no per-WS alternative (scalar String, no such
#      LCM field, deliberate refusal). Stale entries fail.
#   2. Bare-ITsString getter rows: a Get* method whose Set*
#      sibling takes a WS parameter and whose body reads a bare
#      ITsString (_ReadTsString / _ReadTsStringForWs / .Text)
#      must itself take a WS parameter, or be recorded in
#      _BARE_GETTER_EXEMPT with its reason. This is the seam the
#      next slice would come from (GetSource/GetImportResidue
#      had no wsHandle at all before #1687/#1689).
#   3. Scripture owning-collection rows: no Scripture Operations
#      file may access FootnotesOS -- IScrBook.FootnotesOS is the
#      IScrFootnote sequence, not the IScrBookAnnotations
#      container (Scripture.BookAnnotationsOS is). #1661/#1663
#      moved every site; a new access fails until a real footnote
#      Operations class exists to own it.
#   4. Paired-verb rows: Resolve/Unresolve must both exist on
#      ScrNoteOperations (.py and .pyi) -- #1667 was a docstring-
#      promised pair with one side missing.
#
#   Named residuals: ScrNote.Create's ``type`` parameter and
#   ScrAnnotations.Create's ``type`` parameter are still dropped
#   (no verified AnnotationTypeRA mapping; needs a live ruling),
#   and BeginRef/EndRef BCV refs remain unset. Whether a new
#   same-named field is scalar or multistring is not statically
#   decidable; seam 1 forces that decision into _WS_IGNORED.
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
_WS_PARAMS = {"ws", "wsHandle", "ws_handle"}

# (file, function, param) -> why the WS parameter legitimately has
# no effect. Stale entries fail.
_WS_IGNORED = {
    ("Lists/AgentOperations.py", "GetDescription", "wsHandle"):
        "ICmAgent has no Description member (#350); returns ''",
    ("Lists/AgentOperations.py", "SetDescription", "wsHandle"):
        "ICmAgent has no Description member (#350); no-op",
    ("Lists/AgentOperations.py", "GetVersion", "wsHandle"):
        "ICmAgent.Version is monolingual Unicode, no per-WS slot",
    ("Lists/AgentOperations.py", "SetVersion", "wsHandle"):
        "ICmAgent.Version is monolingual Unicode, no per-WS slot",
    ("Lists/OverlayOperations.py", "Create", "wsHandle"):
        "ICmOverlay.Name is a plain string, not multilingual",
    ("Lists/OverlayOperations.py", "GetName", "wsHandle"):
        "ICmOverlay.Name is a plain string, not multilingual",
    ("Lists/OverlayOperations.py", "SetName", "wsHandle"):
        "ICmOverlay.Name is a plain string, not multilingual",
    ("Lists/OverlayOperations.py", "GetDescription", "wsHandle"):
        "ICmOverlay has no Description member; returns ''",
    ("Lists/OverlayOperations.py", "SetDescription", "wsHandle"):
        "ICmOverlay has no Description member; no-op",
    ("Notebook/PersonOperations.py", "GetGender", "wsHandle"):
        "ICmPerson.Gender is an integer code, no per-WS slot",
    ("Notebook/PersonOperations.py", "SetGender", "wsHandle"):
        "ICmPerson.Gender is an integer code, no per-WS slot",
    ("Notebook/PersonOperations.py", "GetEmail", "wsHandle"):
        "ICmPerson.Email is a plain string, no per-WS slot",
    ("Notebook/PersonOperations.py", "SetEmail", "wsHandle"):
        "ICmPerson.Email is a plain string, no per-WS slot",
    ("Notebook/PersonOperations.py", "GetPhone", "wsHandle"):
        "ICmPerson.Phone is a plain string, no per-WS slot",
    ("Notebook/PersonOperations.py", "SetPhone", "wsHandle"):
        "ICmPerson.Phone is a plain string, no per-WS slot",
    ("Notebook/PersonOperations.py", "GetNotes", "wsHandle"):
        "ICmPerson has no notes field (#352); always raises",
    ("Notebook/PersonOperations.py", "AddNote", "wsHandle"):
        "ICmPerson has no notes field (#352); always raises",
    ("TextsWords/WfiMorphBundleOperations.py", "SetGloss", "wsHandle"):
        "deliberate refusal: bundle gloss is derived from SenseRA",
}

# (file, class, getter) -> why no WS parameter is correct despite
# a WS-taking setter sibling. Stale entries fail.
_BARE_GETTER_EXEMPT = {
    ("Lexicon/LexEntryOperations.py", "LexEntryOperations", "GetHeadword"):
        "computed display form (lexeme + homograph), LCM-resolved WS",
}


def _functions():
    for path in sorted(_CODE.rglob("*.py")):
        rel = str(path.relative_to(_CODE))
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                yield rel, path, node


def _ws_rows():
    rows = []
    for rel, _path, node in _functions():
        args = [a.arg for a in node.args.args + node.args.kwonlyargs]
        used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        for param in args:
            if param in _WS_PARAMS:
                rows.append((rel, node.name, param, param in used))
    return rows


@pytest.mark.parametrize(
    "rel,func,param,used", _ws_rows(),
    ids=[f"{r[0]}:{r[1]}:{r[2]}" for r in _ws_rows()],
)
def test_ws_parameter_is_honored(rel, func, param, used):
    if used:
        assert (rel, func, param) not in _WS_IGNORED, (
            f"{rel}:{func} now uses {param}; remove its stale "
            "_WS_IGNORED entry"
        )
    else:
        assert (rel, func, param) in _WS_IGNORED, (
            f"{rel}:{func} takes {param} but never references it: "
            "honor it, or record in _WS_IGNORED why the field has "
            "no per-WS alternative"
        )


def _resolved_unused_rows():
    # Param resolved (wsHandle = self.__WSHandle(wsHandle)) then
    # never loaded again: the DataNotebook.Find shape, where the
    # resolver call made seam 1 pass while the read ignored WS.
    rows = []
    for rel, _path, node in _functions():
        args = [a.arg for a in node.args.args + node.args.kwonlyargs]
        for param in args:
            if param not in _WS_PARAMS:
                continue
            loads = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Name) and n.id == param
                and isinstance(n.ctx, ast.Load)
            ]
            assigns = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Assign)
                and any(
                    isinstance(t, ast.Name) and t.id == param
                    for t in n.targets
                )
            ]
            for assign in assigns:
                rows.append((
                    rel, node.name, param,
                    any(n.lineno > assign.lineno for n in loads),
                ))
    return rows


@pytest.mark.parametrize(
    "rel,func,param,used_after", _resolved_unused_rows(),
    ids=[f"{r[0]}:{r[1]}:{r[2]}" for r in _resolved_unused_rows()],
)
def test_resolved_ws_is_used(rel, func, param, used_after):
    assert used_after, (
        f"{rel}:{func} resolves {param} then never uses it: the "
        "read/write that follows silently uses another WS"
    )


def test_ws_ignored_entries_are_not_stale():
    live = {(r[0], r[1], r[2]) for r in _ws_rows() if not r[3]}
    assert set(_WS_IGNORED) == live


def _bare_getter_rows():
    rows = []
    for path in sorted(_CODE.rglob("*.py")):
        rel = str(path.relative_to(_CODE))
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
            methods = {
                n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)
            }
            for name, node in methods.items():
                if not name.startswith("Get"):
                    continue
                setter = methods.get("Set" + name[3:])
                if setter is None:
                    continue
                setter_args = [a.arg for a in setter.args.args]
                if not any(a in _WS_PARAMS for a in setter_args):
                    continue
                seg = ast.get_source_segment(src, node) or ""
                if not any(
                    marker in seg
                    for marker in ("_ReadTsString", ".Text", "best_analysis_text")
                ):
                    continue
                args = [a.arg for a in node.args.args]
                rows.append(
                    (rel, cls.name, name, any(a in _WS_PARAMS for a in args))
                )
    return rows


@pytest.mark.parametrize(
    "rel,cls,func,has_ws", _bare_getter_rows(),
    ids=[f"{r[0]}:{r[1]}.{r[2]}" for r in _bare_getter_rows()],
)
def test_bare_getter_takes_ws(rel, cls, func, has_ws):
    if has_ws:
        assert (rel, cls, func) not in _BARE_GETTER_EXEMPT, (
            f"{cls}.{func} now takes a WS parameter; remove its "
            "stale _BARE_GETTER_EXEMPT entry"
        )
    else:
        assert (rel, cls, func) in _BARE_GETTER_EXEMPT, (
            f"{cls}.{func} reads bare text with no WS parameter "
            "while its setter takes one: add wsHandle and honor "
            "it, or record the exemption reason"
        )


def test_bare_getter_exempt_entries_are_not_stale():
    live = {(r[0], r[1], r[2]) for r in _bare_getter_rows() if not r[3]}
    assert set(_BARE_GETTER_EXEMPT) == live


@pytest.mark.parametrize(
    "path", sorted((_CODE / "Scripture").glob("*.py")),
    ids=lambda p: p.name,
)
def test_scripture_never_uses_footnotes_os(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    hits = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and node.attr == "FootnotesOS"
    ]
    assert not hits, (
        f"{path.name}:{hits} accesses FootnotesOS (the footnote "
        "sequence); book annotations live in "
        "TranslatedScriptureOA.BookAnnotationsOS"
    )


def test_scrnote_resolve_unresolve_parity():
    for suffix in (".py", ".pyi"):
        path = _CODE / "Scripture" / f"ScrNoteOperations{suffix}"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {
            node.name
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef)
        }
        assert {"Resolve", "Unresolve", "IsResolved"} <= names, (
            f"ScrNoteOperations{suffix} missing paired verbs: "
            f"{ {'Resolve', 'Unresolve', 'IsResolved'} - names }"
        )
