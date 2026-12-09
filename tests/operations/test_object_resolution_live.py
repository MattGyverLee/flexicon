#
#   test_object_resolution_live.py
#
#   Live ClassName walk for typed object resolution (decision record
#   docs/decisions/02-typed-object-resolution.md, decision 5).
#
#   The concrete interface of every LCM object is derived from its class
#   name ("I" + ClassName in SIL.LCModel). This walk proves that rule on
#   real data: every ClassName in Sena 3 must resolve to an interface its
#   objects cast to, and "is a" by interface assignability must agree with
#   the model's own class hierarchy. Class names the walk proves missing or
#   uncastable are the only ones allowed in INTERFACE_EXCEPTIONS.
#
#   Set OBJECT_RESOLUTION_WALK_OUT=<path.json> to write the walk's
#   findings as evidence.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import json
import os
import pathlib

import pytest

from flexicon.code.Shared import object_resolution as resolution

pytestmark = pytest.mark.requires_live_project

CODE_ROOT = pathlib.Path(__file__).resolve().parents[2] / "flexicon" / "code"


def _walk_classnames(project):
    """{ClassName: (count, sample object)} over every object in the project."""
    found = {}
    repo = project.project.ServiceLocator.ObjectRepository
    for obj in repo.AllInstances():
        name = obj.ClassName
        count, sample = found.get(name, (0, obj))
        found[name] = (count + 1, sample)
    return found


def _model_classes(project):
    """{class name: base class name or None} for every class in the model."""
    from SIL.LCModel.Infrastructure import IFwMetaDataCacheManaged

    mdc = IFwMetaDataCacheManaged(project.project.MetaDataCacheAccessor)
    classes = {}
    for clid in mdc.GetClassIds():
        name = mdc.GetClassName(clid)
        try:
            base = mdc.GetBaseClsId(clid)
        except Exception:  # CmObject, the root, "has no base class"
            base = None
        classes[name] = mdc.GetClassName(base) if base and base != clid else None
    return classes


def _expected_literals():
    """
    Every class-name literal passed as ``expected`` to a resolver, inline
    or through a module-level constant (``_RULE_CLASSES = (...)``).
    """
    names = set()
    for path in CODE_ROOT.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        constants = {
            target.id: stmt.value
            for stmt in tree.body if isinstance(stmt, ast.Assign)
            for target in stmt.targets if isinstance(target, ast.Name)
        }
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            fname = func.attr if isinstance(func, ast.Attribute) else (
                func.id if isinstance(func, ast.Name) else None)
            if fname not in ("_Resolve", "resolve") or len(node.args) < 2:
                continue
            arg = node.args[1]
            if isinstance(arg, ast.Name):
                arg = constants.get(arg.id, arg)
            elts = arg.elts if isinstance(arg, ast.Tuple) else [arg]
            for elt in elts:
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                    names.add(elt.value)
    return names


class TestClassNameWalk:
    @pytest.mark.live_phase("object_resolution", "read")
    def test_every_classname_in_sena3_resolves_to_a_castable_interface(
            self, sena3_sandbox):
        from SIL.LCModel import ICmObject

        found = _walk_classnames(sena3_sandbox)
        model = _model_classes(sena3_sandbox)

        missing, uncastable, wrong_view, not_cmobject = [], [], [], []
        for name, (count, sample) in sorted(found.items()):
            interface = resolution.interface_for(name)
            if interface is None:
                missing.append(name)
                continue
            try:
                cast = interface(sample)
            except Exception as exc:  # the walk records, then fails below
                uncastable.append(f"{name}: {type(exc).__name__}: {exc}")
                continue
            if cast.ClassName != name:
                wrong_view.append(name)
            # is_a() treats every class as a CmObject; prove that here.
            if not issubclass(interface, ICmObject):
                not_cmobject.append(name)

        # "is a" must mirror the model hierarchy for every model class.
        hierarchy_breaks, model_missing = [], []
        for name, base in sorted(model.items()):
            if resolution.interface_for(name) is None:
                model_missing.append(name)
                continue
            if base and not resolution.is_a(name, base):
                hierarchy_breaks.append(f"{name} -> {base}")

        literals = sorted(_expected_literals())
        bad_literals = [n for n in literals
                        if resolution.interface_for(n) is None]

        findings = {
            "classnames_in_sena3": len(found),
            "objects_walked": sum(c for c, _ in found.values()),
            "model_classes": len(model),
            "missing": missing,
            "uncastable": uncastable,
            "wrong_view": wrong_view,
            "not_cmobject": not_cmobject,
            "model_classes_without_interface": model_missing,
            "hierarchy_breaks": hierarchy_breaks,
            "expected_literals": len(literals),
            "expected_literals_without_interface": bad_literals,
            "classnames": {n: c for n, (c, _) in sorted(found.items())},
        }
        out = os.environ.get("OBJECT_RESOLUTION_WALK_OUT")
        if out:
            pathlib.Path(out).write_text(json.dumps(findings, indent=2),
                                         encoding="utf-8")
        print(f"[INFO] walked {findings['objects_walked']} objects, "
              f"{len(found)} ClassNames, {len(model)} model classes")

        # Sena 3 holds 91 ClassNames (2026-12-07); far fewer means the walk
        # did not reach the project's objects.
        assert len(found) > 50, f"suspiciously few ClassNames: {len(found)}"
        assert not missing, f"ClassNames with no interface: {missing}"
        assert not uncastable, f"ClassNames that do not cast: {uncastable}"
        assert not wrong_view, f"casts that changed ClassName: {wrong_view}"
        assert not not_cmobject, f"not a CmObject: {not_cmobject}"
        assert not hierarchy_breaks, (
            f"'is a' disagrees with the model hierarchy: {hierarchy_breaks}")
        assert not bad_literals, (
            f"_Resolve expected names with no interface: {bad_literals}")

    @pytest.mark.live_phase("object_resolution", "read")
    def test_is_a_rejects_unrelated_and_sibling_classes(self, sena3_sandbox):
        assert resolution.is_a("PartOfSpeech", "CmPossibility")
        assert resolution.is_a("FsClosedFeature", "FsFeatDefn")
        assert not resolution.is_a("FsComplexFeature", "FsClosedFeature")
        assert not resolution.is_a("LexSense", "LexEntry")
        assert not resolution.is_a("CmPossibility", "PartOfSpeech")
        assert resolution.is_a("LexSense", ("LexEntry", "LexSense"))
