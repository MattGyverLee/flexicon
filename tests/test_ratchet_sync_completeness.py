#
#   test_ratchet_sync_completeness.py
#
#   Offline ratchet: for every operations class that defines
#   GetSyncableProperties and/or Duplicate, the field list each side
#   hand-maintains must agree. A field Duplicate copies but Get does
#   not export is invisible to sync comparison; a field Get exports
#   but Duplicate does not copy is silently lost on duplication.
#   Either asymmetry must be fixed or allowlisted below with a
#   reason. (The member ratchet in
#   test_syncable_properties_member_ratchet.py only checks that
#   hasattr names exist; it cannot see a missing field.)
#
#   Extractor scope (AST only, no LCM): classes that DEFINE
#   GetSyncableProperties and/or Duplicate under flexicon/code
#   (inherited pairs are fenced once, at the defining class).
#   Get keys: props/result subscript stores, dict literals assigned
#   to props/result or returned, props.update/setdefault, for-loops
#   over literal/class/module constant string lists, and private
#   helpers called with the props dict (string arguments bound to
#   helper parameters, including f"{key}Guid" shapes).
#   Duplicate fields: assignments / CopyAlternatives / set_String /
#   Add / Insert / Clear on the returned duplicate object (the root),
#   setattr(root, ...), self.Set<Field>(root, ...), getattr(root,
#   <loopvar>) collections, MakeFeatStruc(owner=root), dict-literal
#   duplicates, and private helpers the root is passed into.
#   clone_properties(source, root) is a wildcard covering the
#   Get-subset-of-Duplicate direction only.
#   Nested child copies inside a deep Duplicate (new senses,
#   allomorphs, pictures, ...) are NOT the root and do not count.
#
#   Fail-closed: a dynamic shape the extractor cannot enumerate
#   (props[<unbound variable>], **unpacking into props,
#   setattr(root, <unbound variable>), ...) fails the fence naming
#   the site, instead of silently under-counting a side.
#
#   Known non-asymmetries this fence cannot see, recorded here so
#   they are not mistaken for completeness: fields NEITHER side
#   mentions (the CmPossibility inherited tail -- BackColor, Hidden,
#   ForeColor, ...; PossibilityList list-level configuration, whose
#   Get/Duplicate are item-level), and export-format defects where
#   both sides name the field but Apply cannot consume the value
#   (PossibilityItem/Agent multistring dicts keyed by writing-system
#   HANDLE as a string, where generic Apply expects a writing-system
#   Id -- changing that export format is a design ruling).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent / "flexicon" / "code"


def const_strs(node, consts):
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        out = []
        for e in node.elts:
            if isinstance(e, ast.Constant) and isinstance(e.value, str):
                out.append(e.value)
            elif isinstance(e, ast.Tuple):  # (name, ...) pairs?
                if (
                    e.elts
                    and isinstance(e.elts[0], ast.Constant)
                    and isinstance(e.elts[0].value, str)
                ):
                    out.append(e.elts[0].value)
                else:
                    return None
            else:
                return None
        return out
    if isinstance(node, ast.Name):
        return consts.get(node.id)
    if isinstance(node, ast.Attribute):
        return consts.get(node.attr)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.Dict):
        ks = [
            k.value
            for k in node.keys
            if isinstance(k, ast.Constant) and isinstance(k.value, str)
        ]
        return ks if len(ks) == len(node.keys) else None
    return None


class FileInfo:
    def __init__(self, p):
        self.p = p
        self.tree = ast.parse(p.read_text())
        self.consts = {}
        self.funcs = {}
        self.classes = {}
        for n in self.tree.body:
            if isinstance(n, ast.FunctionDef):
                self.funcs[n.name] = n
            if isinstance(n, ast.ClassDef):
                self.classes[n.name] = n
        # consts module + class, iterate
        for _ in range(3):
            for n in ast.walk(self.tree):
                if isinstance(n, ast.Assign):
                    for t in n.targets:
                        if isinstance(t, ast.Name):
                            v = const_strs(n.value, self.consts)
                            if v:
                                self.consts[t.id] = v
                if (
                    isinstance(n, ast.AnnAssign)
                    and isinstance(n.target, ast.Name)
                    and n.value
                ):
                    v = const_strs(n.value, self.consts)
                    if v:
                        self.consts[n.target.id] = v


files = {p: FileInfo(p) for p in ROOT.rglob("*.py")}
registry = {}
for p, fi in files.items():
    for name, c in fi.classes.items():
        bases = [
            b.id
            if isinstance(b, ast.Name)
            else b.attr
            if isinstance(b, ast.Attribute)
            else ast.unparse(b)
            for b in c.bases
        ]
        registry.setdefault(name, []).append((p, fi, c, bases))


def methods(c):
    return {
        m.name: m
        for m in c.body
        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def bases_of(c):
    return [
        b.id
        if isinstance(b, ast.Name)
        else b.attr
        if isinstance(b, ast.Attribute)
        else ""
        for b in c.bases
    ]


def resolve_method(classname, meth, seen=None):
    seen = seen or set()
    if classname in seen:
        return None
    seen.add(classname)
    for p, fi, c, bases in registry.get(classname, []):
        ms = methods(c)
        if meth in ms:
            return (p, fi, c, ms[meth])
        for b in bases:
            r = resolve_method(b, meth, seen)
            if r:
                return r
    return None


def find_helper(fi, c, name):
    ms = methods(c)
    if name in ms:
        return (fi, c, ms[name])
    for b in bases_of(c):
        r = resolve_method(b, name)
        if r:
            return (r[1], r[2], r[3])
    if name in fi.funcs:
        return (fi, c, fi.funcs[name])
    return None


def params_of(fn):
    a = fn.args
    return [x.arg for x in a.posonlyargs + a.args]


def bind_args(fn, call, is_method):
    ps = params_of(fn)
    if is_method and ps:
        ps = ps[1:]
    bound = {}
    for i, arg in enumerate(call.args):
        if i < len(ps):
            bound[ps[i]] = arg
    for kw in call.keywords:
        if kw.arg:
            bound[kw.arg] = kw.value
    return bound


# ---------- Get ----------
def get_keys(classname):
    r = resolve_method(classname, "GetSyncableProperties")
    if not r:
        return None, set(), []
    _p, fi, c, fn = r
    keys = set()
    dyn = []
    # stack: (fn,fi,c,str_bindings{name:[values]},depth)
    stack = [(fn, fi, c, {}, 0)]
    seen = set()
    while stack:
        func, ffi, cc, binds, d = stack.pop()
        sig = (id(func), tuple(sorted((k, tuple(v)) for k, v in binds.items())))
        if sig in seen:
            continue
        seen.add(sig)
        loopvars = dict(binds)
        for n in ast.walk(func):
            if isinstance(n, ast.For):
                v = const_strs(n.iter, ffi.consts)
                if isinstance(n.target, ast.Name) and v:
                    loopvars[n.target.id] = sorted(
                        set(loopvars.get(n.target.id, [])) | set(v)
                    )
                elif (
                    isinstance(n.target, ast.Tuple)
                    and v
                    and n.target.elts
                    and isinstance(n.target.elts[0], ast.Name)
                ):
                    loopvars[n.target.elts[0].id] = sorted(
                        set(loopvars.get(n.target.elts[0].id, [])) | set(v)
                    )

        def resolve_key(node, loopvars=loopvars):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                return [node.value]
            if isinstance(node, ast.Name) and node.id in loopvars:
                return loopvars[node.id]
            if isinstance(node, ast.JoinedStr):
                # f"{key}Guid" / f"{key}..."
                ok = True
                combos = [""]
                for v in node.values:
                    if isinstance(v, ast.Constant):
                        combos = [x + str(v.value) for x in combos]
                    elif (
                        isinstance(v, ast.FormattedValue)
                        and isinstance(v.value, ast.Name)
                        and v.value.id in loopvars
                    ):
                        combos = [x + y for x in combos for y in loopvars[v.value.id]]
                    else:
                        ok = False
                        break
                return combos if ok else None
            return None

        for n in ast.walk(func):
            if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store):
                base = n.value.id if isinstance(n.value, ast.Name) else None
                if base in ("props", "result", "properties", "sync_props"):
                    ks = resolve_key(n.slice)
                    if ks:
                        keys.update(ks)
                    else:
                        dyn.append((func.name, n.lineno, ast.unparse(n)[:100]))
            if isinstance(n, (ast.Assign, ast.Return)):
                val = n.value
                targets = (
                    [t.id for t in n.targets if isinstance(t, ast.Name)]
                    if isinstance(n, ast.Assign)
                    else ["<return>"]
                )
                if any(
                    t in ("props", "result", "properties", "<return>") for t in targets
                ) and isinstance(val, ast.Dict):
                    for k in val.keys:
                        if k is None:
                            dyn.append((func.name, n.lineno, "**unpack"))
                        else:
                            ks = resolve_key(k)
                            if ks:
                                keys.update(ks)
                            else:
                                dyn.append(
                                    (func.name, n.lineno, "dictkey " + ast.unparse(k))
                                )
            if isinstance(n, ast.Call):
                f = n.func
                if (
                    isinstance(f, ast.Attribute)
                    and f.attr in ("update", "setdefault")
                    and isinstance(f.value, ast.Name)
                    and f.value.id in ("props", "result", "properties")
                ):
                    for a in n.args:
                        if isinstance(a, ast.Dict):
                            for k in a.keys:
                                ks = resolve_key(k) if k else None
                                if ks:
                                    keys.update(ks)
                                else:
                                    dyn.append(
                                        (func.name, n.lineno, ast.unparse(n)[:100])
                                    )
                        elif isinstance(a, ast.Constant) and isinstance(a.value, str):
                            keys.add(a.value)
                        else:
                            dyn.append((func.name, n.lineno, ast.unparse(n)[:100]))
                # follow helpers
                if d < 5:
                    helper = None
                    is_method = False
                    if (
                        isinstance(f, ast.Attribute)
                        and isinstance(f.value, ast.Name)
                        and f.value.id == "self"
                        and f.attr.startswith("_")
                    ):
                        helper = find_helper(ffi, cc, f.attr)
                        is_method = True
                    elif (
                        isinstance(f, ast.Name)
                        and f.id.startswith("_")
                        and f.id in ffi.funcs
                    ):
                        helper = (ffi, cc, ffi.funcs[f.id])
                    elif (
                        isinstance(f, ast.Attribute)
                        and isinstance(f.value, ast.Call)
                        and isinstance(f.value.func, ast.Name)
                        and f.value.func.id == "super"
                        and f.attr == "GetSyncableProperties"
                    ):
                        for b in bases_of(cc):
                            rr = resolve_method(b, "GetSyncableProperties")
                            if rr and rr[2] is not cc:
                                helper = (rr[1], rr[2], rr[3])
                                is_method = True
                                break
                    # Follow only helpers handed the props dict (or a
                    # super().GetSyncableProperties call): following
                    # every private helper would import keys from
                    # value-building helpers (e.g. _GetFeatureStruc's
                    # nested result dict) that are not sync fields.
                    props_arg = any(
                        isinstance(a, ast.Name)
                        and a.id in ("props", "result", "properties")
                        for a in n.args
                    )
                    super_get = (
                        isinstance(f, ast.Attribute)
                        and f.attr == "GetSyncableProperties"
                    )
                    if helper and (props_arg or super_get):
                        hfi, hc, hfn = helper
                        bound = bind_args(hfn, n, is_method)
                        nb = {}
                        for k, arg in bound.items():
                            v = const_strs(arg, ffi.consts)
                            if v:
                                nb[k] = v
                            elif isinstance(arg, ast.Name) and arg.id in loopvars:
                                nb[k] = loopvars[arg.id]
                        stack.append((hfn, hfi, hc, nb, d + 1))
    return r, keys, dyn


# ---------- Duplicate ----------
ROOT_CREATE = ("Create", "InsertAt", "_CreateWithGuid", "create")


def dup_fields(classname):
    r = resolve_method(classname, "Duplicate")
    if not r:
        return None, set(), [], False
    _p, fi, c, fn = r
    fields = set()
    dyn = []
    wildcard = False
    # stack (fn,fi,c,root_names:set,binds,depth)
    stack = [(fn, fi, c, set(), {}, 0)]
    seen = set()
    while stack:
        func, ffi, cc, roots, binds, d = stack.pop()
        roots = set(roots)
        # identify root vars in this func: assigned factory.Create()/self.Create()/InsertAt/dict literal named duplicate-ish, or returned var created...
        for n in ast.walk(func):
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
            ):
                var = n.targets[0].id
                val = n.value
                is_create = False
                if isinstance(val, ast.Call):
                    f = val.func
                    fname = (
                        f.attr
                        if isinstance(f, ast.Attribute)
                        else f.id
                        if isinstance(f, ast.Name)
                        else ""
                    )
                    if (
                        fname == "Create"
                        and isinstance(f, ast.Attribute)
                        and not (isinstance(f.value, ast.Name) and f.value.id == "self")
                    ):
                        is_create = True  # factory.Create()
                    if (
                        fname in ("Create", "InsertAt")
                        and isinstance(f, ast.Attribute)
                        and isinstance(f.value, ast.Name)
                        and f.value.id == "self"
                    ):
                        is_create = True
                if isinstance(val, ast.Dict) and var in (
                    "duplicate",
                    "dup",
                    "new_item",
                    "result",
                ):
                    is_create = True
                    for k in val.keys:
                        if isinstance(k, ast.Constant) and isinstance(k.value, str):
                            fields.add(k.value)
                # only root if: top-level Duplicate (d==0) OR var is... in helper, created vars are children unless helper root-bound param is target and created var returned? _deep_copy creates duplicate but copies via helper with that var as root arg - handled by arg mapping at call site inside helper.
                if is_create and d == 0:
                    pass  # root determined by return below
        if d == 0:
            for n in ast.walk(func):
                if isinstance(n, ast.Return) and isinstance(n.value, ast.Name):
                    roots.add(n.value.id)
        sig = (
            id(func),
            tuple(sorted(roots)),
            tuple(sorted((k, tuple(v)) for k, v in binds.items())),
        )
        if sig in seen:
            continue
        seen.add(sig)
        loopvars = dict(binds)
        for n in ast.walk(func):
            if isinstance(n, ast.For) and isinstance(n.target, ast.Name):
                v = const_strs(n.iter, ffi.consts)
                if v:
                    loopvars[n.target.id] = sorted(
                        set(loopvars.get(n.target.id, [])) | set(v)
                    )

        def chain(node):
            ch = []
            cur = node
            while isinstance(cur, ast.Attribute):
                ch.append(cur.attr)
                cur = cur.value
            ch.reverse()
            return (cur.id if isinstance(cur, ast.Name) else None), ch

        getattr_vars = {}
        for n in ast.walk(func):
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Name)
                and n.value.func.id == "getattr"
                and len(n.value.args) >= 2
                and isinstance(n.value.args[0], ast.Name)
                and n.value.args[0].id in roots
            ):
                a = n.value.args[1]
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    getattr_vars[n.targets[0].id] = [a.value]
                elif isinstance(a, ast.Name) and a.id in loopvars:
                    getattr_vars[n.targets[0].id] = loopvars[a.id]
        for n in ast.walk(func):
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Attribute):
                        rn, ch = chain(t)
                        if rn in roots and ch:
                            fields.add(ch[0])
                    elif (
                        isinstance(t, ast.Subscript)
                        and isinstance(t.value, ast.Name)
                        and t.value.id in roots
                        and isinstance(t.slice, ast.Constant)
                    ):
                        fields.add(t.slice.value)
            if isinstance(n, ast.Call):
                f = n.func
                fname = (
                    f.attr
                    if isinstance(f, ast.Attribute)
                    else f.id
                    if isinstance(f, ast.Name)
                    else ""
                )
                if (
                    fname == "clone_properties"
                    and len(n.args) >= 2
                    and isinstance(n.args[1], ast.Name)
                    and n.args[1].id in roots
                ):
                    wildcard = True
                # MakeFeatStruc(specs, owner=root) attaches a rebuilt
                # feature structure to root.FeaturesOA (NaturalClass).
                if fname == "MakeFeatStruc" and any(
                    kw.arg == "owner"
                    and isinstance(kw.value, ast.Name)
                    and kw.value.id in roots
                    for kw in n.keywords
                ):
                    fields.add("FeaturesOA")
                if isinstance(f, ast.Attribute) and fname in (
                    "CopyAlternatives",
                    "set_String",
                    "Add",
                    "Insert",
                    "Clear",
                    "append",
                    "extend",
                    "Remove",
                ):
                    rn, ch = chain(f.value)
                    if rn in roots and ch:
                        fields.add(ch[0])
                    if isinstance(f.value, ast.Name) and f.value.id in getattr_vars:
                        fields.update(getattr_vars[f.value.id])
                if (
                    fname == "setattr"
                    and len(n.args) >= 2
                    and isinstance(n.args[0], ast.Name)
                    and n.args[0].id in roots
                ):
                    a = n.args[1]
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        fields.add(a.value)
                    elif isinstance(a, ast.Name) and a.id in loopvars:
                        fields.update(loopvars[a.id])
                    else:
                        dyn.append((func.name, n.lineno, ast.unparse(n)[:100]))
                if (
                    isinstance(f, ast.Attribute)
                    and isinstance(f.value, ast.Name)
                    and f.value.id == "self"
                    and fname.startswith("Set")
                    and len(fname) > 3
                    and n.args
                    and isinstance(n.args[0], ast.Name)
                    and n.args[0].id in roots
                ):
                    fields.add(fname[3:])
                # _set_multistring(root.X, ...) / _copy*(root.X,...)
                if fname.startswith("_"):
                    for a in n.args:
                        if isinstance(a, ast.Attribute):
                            rn, ch = chain(a)
                            if rn in roots and ch:
                                fields.add(ch[0])
                # follow private helpers with root mapping
                if d < 5:
                    helper = None
                    is_method = False
                    if (
                        isinstance(f, ast.Attribute)
                        and isinstance(f.value, ast.Name)
                        and f.value.id == "self"
                        and f.attr.startswith("_")
                    ):
                        helper = find_helper(ffi, cc, f.attr)
                        is_method = True
                    elif (
                        isinstance(f, ast.Name)
                        and f.id.startswith("_")
                        and f.id in ffi.funcs
                    ):
                        helper = (ffi, cc, ffi.funcs[f.id])
                    if helper and helper[2] is not func:
                        hfi, hc, hfn = helper
                        bound = bind_args(hfn, n, is_method)
                        hroots = set()
                        nb = {}
                        # created vars in this func that are passed as target: if arg var was created in this func (factory.Create) and helper copies into it, treat param as root ONLY if this func is Duplicate or arg already root...
                        # Determine created vars here
                        created = set()
                        for m in ast.walk(func):
                            if (
                                isinstance(m, ast.Assign)
                                and len(m.targets) == 1
                                and isinstance(m.targets[0], ast.Name)
                                and isinstance(m.value, ast.Call)
                            ):
                                mf = m.value.func
                                mfname = (
                                    mf.attr if isinstance(mf, ast.Attribute) else ""
                                )
                                if mfname == "Create":
                                    created.add(m.targets[0].id)
                        for k, arg in bound.items():
                            if isinstance(arg, ast.Name) and (
                                arg.id in roots or (d == 0 and arg.id in created)
                            ):
                                hroots.add(k)
                            v = const_strs(arg, ffi.consts)
                            if v:
                                nb[k] = v
                            elif isinstance(arg, ast.Name) and arg.id in loopvars:
                                nb[k] = loopvars[arg.id]
                        # Only follow if root passed or helper name suggests copy/duplicate of root; following all _helpers may pollute via created vars (they aren't roots in helper since d>0) - safe.
                        stack.append((hfn, hfi, hc, hroots, nb, d + 1))
    return r, fields, dyn, wildcard


# ---------------------------------------------------------------------------
# Alias normalization
#
# Get keys that are not the real LCM field name but that the class's
# ApplySyncableProperties demonstrably maps onto the field Duplicate
# copies. Only those normalize. A legacy alias key that generic
# Apply silently drops does NOT normalize -- it is allowlisted below
# as alias-apply-drop, so the drop stays visible.
# ---------------------------------------------------------------------------

_ALIASES = {
    ("AllomorphOperations", "MsEnvFeatures"): "MsEnvFeaturesOA",
    ("AllomorphOperations", "MsEnvFeaturesGuid"): "MsEnvFeaturesOA",
    ("POSOperations", "DefaultFeatures"): "DefaultFeaturesOA",
    ("POSOperations", "DefaultFeaturesGuid"): "DefaultFeaturesOA",
    ("POSOperations", "InherFeatVal"): "InherFeatValOA",
    ("POSOperations", "InherFeatValGuid"): "InherFeatValOA",
    ("PhonemeOperations", "Features"): "FeaturesOA",
    ("PhonemeOperations", "FeaturesGuid"): "FeaturesOA",
    ("NaturalClassOperations", "Features"): "FeaturesOA",
    ("NaturalClassOperations", "FeaturesGuid"): "FeaturesOA",
    # Etymology Apply renames Source -> LanguageNotes and rebuilds
    # LanguageRS from language_rs.
    ("EtymologyOperations", "Source"): "LanguageNotes",
    ("EtymologyOperations", "language_rs"): "LanguageRS",
    # LexEntry Apply writes LexemeForm to LexemeFormOA.Form.
    ("LexEntryOperations", "LexemeForm"): "LexemeFormOA",
    # Variant Apply maps each *_rs key onto its *RS field.
    ("VariantOperations", "variant_entry_types_rs"): "VariantEntryTypesRS",
    ("VariantOperations", "component_lexemes_rs"): "ComponentLexemesRS",
    ("VariantOperations", "show_complex_forms_in_rs"): "ShowComplexFormsInRS",
    ("VariantOperations", "complex_entry_types_rs"): "ComplexEntryTypesRS",
    ("VariantOperations", "primary_lexemes_rs"): "PrimaryLexemesRS",
}

# Fields Duplicate sets implicitly by constructing the duplicate
# through Create()/InsertAt() with the source value, so no
# root.<field> assignment exists for the extractor to see. Each
# entry names the construction site; if that site stops passing the
# source value, this table must shrink with it.
_IMPLICIT_DUPLICATE_FIELDS = {
    # Duplicate: self.Create(new_path, label=new_label) -- Create
    # assigns InternalPath from its path argument.
    "MediaOperations": {"InternalPath"},
    # Duplicate: self.InsertAt(parent_text, index, para_text) /
    # self.Create(parent_text, para_text) -- the text argument
    # becomes Contents.
    "ParagraphOperations": {"Contents"},
    # Duplicate: self.Create(new_name, genre=source_genre) -- Create
    # assigns Name (with the " (copy)" suffix) and, via SetGenre,
    # the first GenresRC entry. A text with several genres keeps
    # only the first on Duplicate; that partial copy is deliberate
    # Create semantics, recorded here rather than hidden.
    "TextOperations": {"Name", "GenresRC"},
}

# ---------------------------------------------------------------------------
# Allowlist: (class, field, side) -> reason.
# side "get" = exported by GetSyncableProperties, not copied by
# Duplicate. side "duplicate" = copied by Duplicate, not exported.
# Every entry must stay live: an entry whose asymmetry no longer
# enumerates fails test_allowlist_entries_are_live, so fixing an
# asymmetry forces removing its entry. Reason categories:
# owning-collection, guid-identity, alias-apply-drop, no-duplicate,
# design, deliberate, design-ruling-needed.
# ---------------------------------------------------------------------------

_ALLOWLIST = {
    (
        "AgentOperations",
        "Guid",
        "get",
    ): "guid-identity: Get emits the object's own Guid for sync matching; Duplicate mints a fresh GUID and must not copy it",
    (
        "AnnotationDefOperations",
        "AllowsMultiple",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "HelpString",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "InstanceOf",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "Prompt",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "Description",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "InstanceOfSignature",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "Multi",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnnotationDefOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "AnthropologyOperations",
        "Category",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnthropologyOperations",
        "CategoryRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "AnthropologyOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "CheckOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "DataNotebookOperations",
        "Confidence",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "Status",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "Text",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "Type",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "ConfidenceRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "DescriptionOA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "StatusRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DataNotebookOperations",
        "SubRecordsOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "DataNotebookOperations",
        "TypeRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "DiscourseOperations",
        "RowsOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "FilterOperations",
        "date_created",
        "duplicate",
    ): "deliberate: Duplicate stamps fresh creation/modification dates; Get excludes filter metadata",
    (
        "FilterOperations",
        "date_modified",
        "duplicate",
    ): "deliberate: Duplicate stamps fresh creation/modification dates; Get excludes filter metadata",
    (
        "FilterOperations",
        "guid",
        "duplicate",
    ): "guid-identity: Duplicate mints a fresh GUID for the copy; GetSyncableProperties deliberately does not export it as a syncable field",
    (
        "InflectionFeatureOperations",
        "Abbreviation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "InflectionFeatureOperations",
        "Description",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "InflectionFeatureOperations",
        "Name",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "LexEntryOperations",
        "HomographNumber",
        "get",
    ): "deliberate: Duplicate does not assign a homograph number (documented; caller sets it to distinguish the copy); Get exports it for sync comparison",
    (
        "LexEntryOperations",
        "AlternateFormsOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LexEntryOperations",
        "EtymologyOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LexEntryOperations",
        "PronunciationsOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LexReferenceOperations",
        "Comment",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "LexReferenceOperations",
        "Name",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "LexReferenceOperations",
        "owner_guid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "LexReferenceOperations",
        "targets_rs",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "LexSenseOperations",
        "ExamplesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LexSenseOperations",
        "PicturesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LexSenseOperations",
        "SensesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "LocationOperations",
        "Coordinates",
        "get",
    ): "design-ruling-needed: Get exports coordinates/elevation via accessors with no confirmed LCM backing storage Duplicate could copy (SetCoordinates raises when storage is absent)",
    (
        "LocationOperations",
        "Elevation",
        "get",
    ): "design-ruling-needed: Get exports coordinates/elevation via accessors with no confirmed LCM backing storage Duplicate could copy",
    (
        "LocationOperations",
        "DateCreated",
        "duplicate",
    ): "deliberate: Duplicate stamps DateCreated to now (documented not copied); Get does not export it",
    (
        "LocationOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "MSAOperations",
        "FromMsFeatures",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "FromMsFeaturesGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "InflFeats",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "InflFeatsGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "MsFeatures",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "MsFeaturesGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "ToMsFeatures",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MSAOperations",
        "ToMsFeaturesGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "MorphRuleOperations",
        "Adjacency",
        "get",
    ): "design: Adjacency lives on ad-hoc co-prohibition rules, which Duplicate deliberately rejects (only compound rules and affix templates duplicate); Get exports it for sync",
    (
        "MorphRuleOperations",
        "StratumGuid",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "MorphRuleOperations",
        "EncliticSlotsRS",
        "duplicate",
    ): "design: deep Duplicate copies affix-template slot reference sequences; GetSyncableProperties does not export slot assignments",
    (
        "MorphRuleOperations",
        "PrefixSlotsRS",
        "duplicate",
    ): "design: deep Duplicate copies affix-template slot reference sequences; GetSyncableProperties does not export slot assignments",
    (
        "MorphRuleOperations",
        "ProcliticSlotsRS",
        "duplicate",
    ): "design: deep Duplicate copies affix-template slot reference sequences; GetSyncableProperties does not export slot assignments",
    (
        "MorphRuleOperations",
        "StratumRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "MorphRuleOperations",
        "SuffixSlotsRS",
        "duplicate",
    ): "design: deep Duplicate copies affix-template slot reference sequences; GetSyncableProperties does not export slot assignments",
    (
        "NaturalClassOperations",
        "PhonemeGuids",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NaturalClassOperations",
        "SegmentsRC",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "AnnotationType",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "BeginObject",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "Source",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "AnnotationTypeRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "BeginObjectRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "DateCreated",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "DateModified",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "NoteOperations",
        "SourceRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "OverlayOperations",
        "Guid",
        "get",
    ): "guid-identity: Get emits the object's own Guid for sync matching; Duplicate mints a fresh GUID and must not copy it",
    (
        "POSOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "PersonOperations",
        "PlacesOfResidence",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "PersonOperations",
        "Positions",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "PersonOperations",
        "PlacesOfResidenceRC",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "PersonOperations",
        "PositionsRC",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "PhonFeatureOperations",
        "Abbreviation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "CatalogSourceId",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "Description",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "GlossAbbreviation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "Name",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "RightGlossSep",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "ShowInGloss",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonFeatureOperations",
        "Values",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "PhonemeOperations",
        "CodesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "PhonologicalRuleOperations",
        "StratumRA",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "PossibilityItemOperations",
        "Guid",
        "get",
    ): "guid-identity: Get emits the object's own Guid for sync matching; Duplicate mints a fresh GUID and must not copy it",
    (
        "PossibilityListOperations",
        "SubPossibilitiesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "PronunciationOperations",
        "MediaFilesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "SegmentOperations",
        "BaselineText",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SegmentOperations",
        "BeginOffset",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SegmentOperations",
        "EndOffset",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SegmentOperations",
        "FreeTranslation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SegmentOperations",
        "IsLabel",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SegmentOperations",
        "LiteralTranslation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "SemanticDomainOperations",
        "Questions",
        "get",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed)",
    (
        "SemanticDomainOperations",
        "QuestionsOS",
        "duplicate",
    ): "alias-apply-drop: Get key is a legacy alias, not the real LCM field Duplicate copies; generic Apply drops the alias key (renaming it would break the established sync format -- design ruling needed) Questions aggregates QuestionsOS per writing system.",
    (
        "StStyleOperations",
        "BasedOnGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Context",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Function",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Guid",
        "get",
    ): "guid-identity: Get emits the object's own Guid for sync matching; Duplicate mints a fresh GUID and must not copy it Also no Duplicate method.",
    (
        "StStyleOperations",
        "IsBuiltIn",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "IsFootnoteStyle",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "IsModified",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "IsPublishedTextStyle",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Name",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "NextGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "ShortName",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Structure",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "Type",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StStyleOperations",
        "UserLevel",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StratumOperations",
        "Abbreviation",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StratumOperations",
        "Description",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "StratumOperations",
        "Name",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "TextOperations",
        "DateCreated",
        "get",
    ): "deliberate: Get exports date metadata for comparison; Duplicate creates a new text with fresh dates and Apply does not write them",
    (
        "TextOperations",
        "DateModified",
        "get",
    ): "deliberate: Get exports date metadata for comparison; Duplicate creates a new text with fresh dates and Apply does not write them",
    (
        "TextOperations",
        "media_uris",
        "get",
    ): "design: media URIs live in the owned MediaFilesOA container; Duplicate deliberately does not duplicate media files (documented), while sync exports/applies the URI list",
    (
        "TextOperations",
        "ContentsOA",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "VariantOperations",
        "Bibliography",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "CitationForm",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "Comment",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "DoNotPublishInRC",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "DoNotShowMainEntryInRC",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "HomographNumber",
        "get",
    ): "deliberate: owning-entry field (see Variant owner-entry rows); homograph number is also not assigned by Duplicate",
    (
        "VariantOperations",
        "ImportResidue",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "LexemeForm",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "LiteralMeaning",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "Restrictions",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VariantOperations",
        "SummaryDefinition",
        "get",
    ): "design: owning-entry field -- Get exports the owning LexEntry's field for sync consumers (Apply writes it back on the owner); Duplicate copies only the entry reference itself, not the owning entry",
    (
        "VirtualOrderingOperations",
        "Field",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "VirtualOrderingOperations",
        "Guid",
        "get",
    ): "guid-identity: Get emits the object's own Guid for sync matching; Duplicate mints a fresh GUID and must not copy it Also no Duplicate method.",
    (
        "VirtualOrderingOperations",
        "MemberGuids",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "VirtualOrderingOperations",
        "SourceGuid",
        "get",
    ): "no-duplicate: class implements GetSyncableProperties for sync but has no Duplicate method (design); nothing to be complete against",
    (
        "WfiAnalysisOperations",
        "MeaningsOC",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "WfiAnalysisOperations",
        "MorphBundlesOS",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
    (
        "WfiMorphBundleOperations",
        "InflClassRA",
        "get",
    ): "design: derived key -- IWfiMorphBundle has no InflClassRA member; the value is read from the linked MSA, which Duplicate copies by reference (MsaRA), so the duplicate sees the same inflection class",
    (
        "WordformOperations",
        "AnalysesOC",
        "duplicate",
    ): "owning-collection: deep Duplicate copies owned children; GetSyncableProperties deliberately excludes owning sequences/collections (sync handles children separately)",
}


def _classes_under_fence():
    """Classes defining GetSyncableProperties and/or Duplicate."""
    names = []
    for name in sorted(registry):
        _p, _fi, cls, _bases = registry[name][0]
        ms = methods(cls)
        if name != "BaseOperations" and (
            "GetSyncableProperties" in ms or "Duplicate" in ms
        ):
            names.append(name)
    return names


def _asymmetries(class_name):
    """(get_only, duplicate_only, dynamic_sites) after normalization."""
    _r, get_keys_found, get_dyn = get_keys(class_name)
    _r, dup_fields_found, dup_dyn, wildcard = dup_fields(class_name)
    get = {_ALIASES.get((class_name, k), k) for k in get_keys_found}
    dup = set(dup_fields_found) | _IMPLICIT_DUPLICATE_FIELDS.get(class_name, set())
    get_only = set() if wildcard else get - dup
    return get_only, dup - get, get_dyn + dup_dyn


@pytest.mark.parametrize("class_name", _classes_under_fence())
def test_get_and_duplicate_field_lists_agree(class_name):
    get_only, dup_only, dynamic = _asymmetries(class_name)
    assert not dynamic, (
        f"{class_name}: extractor cannot enumerate dynamic sync-field "
        f"shape(s) {dynamic}; teach the extractor the shape or "
        f"restructure the code -- do not let a side under-count"
    )
    unallowlisted = (
        {(class_name, f, "get") for f in get_only}
        | {(class_name, f, "duplicate") for f in dup_only}
    ) - set(_ALLOWLIST)
    assert not unallowlisted, (
        f"{class_name}: GetSyncableProperties/Duplicate field lists "
        f"disagree at {sorted(unallowlisted)}; copy/export the field "
        f"on the missing side, or allowlist it with a reason"
    )


def test_allowlist_entries_are_live():
    live = set()
    for class_name in _classes_under_fence():
        get_only, dup_only, _dynamic = _asymmetries(class_name)
        live |= {(class_name, f, "get") for f in get_only}
        live |= {(class_name, f, "duplicate") for f in dup_only}
    stale = set(_ALLOWLIST) - live
    assert not stale, (
        f"allowlist entries no longer enumerate an asymmetry "
        f"(fixed or renamed?): {sorted(stale)}; remove them"
    )


# ---------------------------------------------------------------------------
# Generic *RC Apply handling (BaseOperations._collection_props /
# _apply_collection_props): the mechanism that makes the exported
# reference collections above round-trip instead of dropping.
# ---------------------------------------------------------------------------


def _load_rc_helpers():
    """Exec the two helpers from BaseOperations source.

    Importing flexicon.code.BaseOperations runs flexicon/__init__,
    which requires pythonnet (clr); this fence is offline/AST-only
    like the member ratchet, so lift the pure helpers out by AST.
    """
    import logging

    source = (ROOT / "BaseOperations.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    wanted = {"_collection_props", "_apply_collection_props"}
    nodes = [
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted
    ]
    assert {n.name for n in nodes} == wanted
    namespace = {"logger": logging.getLogger("flexicon")}
    # Source is this repo's own BaseOperations.py, parsed above.
    exec(  # noqa: S102
        compile(ast.Module(body=nodes, type_ignores=[]), "BaseOperations.py", "exec"),
        namespace,
    )
    return namespace["_collection_props"], namespace["_apply_collection_props"]


_collection_props, _apply_collection_props = _load_rc_helpers()


class _FakeCollection:
    def __init__(self, members=()):
        self.members = list(members)

    @property
    def Count(self):
        return len(self.members)

    def Clear(self):
        self.members = []

    def Add(self, obj):
        if getattr(obj, "ClassName", None) == "WrongType":
            raise TypeError("wrong type for collection")
        self.members.append(obj)


class _FakeRef:
    def __init__(self, guid, class_name="CmPossibility"):
        self.Guid = guid
        self.ClassName = class_name


class _FakeItem:
    Guid = "item-guid"

    def __init__(self):
        self.SemanticDomainsRC = _FakeCollection([_FakeRef("old")])
        self.Name = "x"


def test_collection_props_selects_only_rc_guid_collections():
    item = _FakeItem()
    props = {
        "SemanticDomainsRC": frozenset({"a", "b"}),
        "GenresRC": ["c"],
        "Name": "text",
        "TranslationsOC": [{"Guid": "d"}],
        "MissingRC": frozenset({"e"}),
        "BadRC": frozenset({1}),
    }
    # MissingRC/BadRC are not attributes of the item / not GUID
    # strings, so they stay with the generic loop (which drops
    # them) rather than being rebuilt here.
    item.GenresRC = _FakeCollection()
    item.BadRC = _FakeCollection()
    assert set(_collection_props(item, props)) == {
        "SemanticDomainsRC",
        "GenresRC",
    }


def test_apply_collection_props_rebuilds_and_warns_on_skips(caplog):
    item = _FakeItem()
    known = {"a": _FakeRef("a"), "w": _FakeRef("w", "WrongType")}

    def resolve(guid):
        if guid not in known:
            raise KeyError(guid)
        return known[guid]

    with caplog.at_level("WARNING", logger="flexicon"):
        changed = _apply_collection_props(
            item,
            {"SemanticDomainsRC": frozenset({"a", "missing", "w"})},
            resolve,
        )
    assert changed
    assert [r.Guid for r in item.SemanticDomainsRC.members] == ["a"]
    assert "missing" in caplog.text


def test_apply_collection_props_fill_gaps_keeps_populated():
    item = _FakeItem()
    changed = _apply_collection_props(
        item,
        {"SemanticDomainsRC": frozenset({"a"})},
        lambda guid: _FakeRef(guid),
        fill_gaps=True,
    )
    assert not changed
    assert [r.Guid for r in item.SemanticDomainsRC.members] == ["old"]

    item.SemanticDomainsRC = _FakeCollection()
    changed = _apply_collection_props(
        item,
        {"SemanticDomainsRC": frozenset({"a"})},
        lambda guid: _FakeRef(guid),
        fill_gaps=True,
    )
    assert changed
    assert [r.Guid for r in item.SemanticDomainsRC.members] == ["a"]
