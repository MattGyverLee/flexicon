#
#   test_grammar_lcm_class_names_contract.py
#
#   Class: TestGrammarLcmClassNamesContract
#          Offline contract guard for issue #960: every LCM ClassName
#          string used in Grammar *Operations modules (resolvers, ClassName
#          discriminators, and module-level class-name tuples/dicts) must
#          correspond to an interface present in
#          tests/contract/snapshots/liblcm_baseline.json, or to a known
#          abstract model base. Stops the #923 class of invented names.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

import ast
import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = REPO_ROOT / "tests" / "contract" / "snapshots" / "liblcm_baseline.json"
GRAMMAR_OPS_DIR = REPO_ROOT / "flexicon" / "code" / "Grammar"
OPERATIONS_GLOB = "*Operations.py"

_RESOLVE_CALLEES = frozenset({"_Resolve", "resolve"})

# Abstract LCM bases referenced by subclass-aware resolvers. Concrete
# subtypes are in the baseline; the base itself is often not a top-level
# reflected type (see issue #931 on MoAdhocProhib / MoCompoundRule).
_ABSTRACT_CLASS_NAMES = frozenset({
    "MoAdhocProhib",
    "MoCompoundRule",
    "PhSegmentRule",
    "PhPhonRule",
    "CmObject",
})

# String looks like an LCM concrete class name (not prose like "Grammatical").
_LCM_CLASS_SHAPE = re.compile(
    r"^(?:PartOfSpeech|"
    r"Mo[A-Z][A-Za-z0-9]*|"
    r"Fs[A-Z][A-Za-z0-9]*|"
    r"Ph[A-Z][A-Za-z0-9]*|"
    r"Cm[A-Z][A-Za-z0-9]*|"
    r"Lex[A-Z][A-Za-z0-9]*)$"
)


def _load_baseline_interfaces():
    raw = BASELINE_PATH.read_text(encoding="utf-8")
    data = json.loads(raw)
    names = set(data["types"].keys())
    names.update(re.findall(r'"(I[A-Z][A-Za-z0-9]+)"', raw))
    return names


def _is_classname_accessor(node):
    """True when *node* reads ClassName, class_type, or a class_name local."""
    if isinstance(node, ast.Name) and node.id == "class_name":
        return True
    if isinstance(node, ast.Attribute) and node.attr in ("ClassName", "class_type"):
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id == "getattr" and len(node.args) >= 2:
            key = node.args[1]
            return isinstance(key, ast.Constant) and key.value == "ClassName"
    return False


def _collect_assign_literals(stmt, constants, found):
    if not isinstance(stmt, ast.Assign):
        return
    val = stmt.value
    if isinstance(val, ast.Dict):
        for v in val.values:
            found |= _lcm_class_candidates(_strings_from_value(v, constants))
    elif isinstance(val, (ast.Tuple, ast.List)):
        target = stmt.targets[0] if stmt.targets else None
        if isinstance(target, ast.Name) and (
                target.id.isupper() or target.id.startswith("_")
        ):
            found |= _lcm_class_candidates(_strings_from_value(val, constants))


def _strings_from_value(node, constants):
    """Collect string constants from an AST value, following simple Name refs."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, ast.Name):
        ref = constants.get(node.id)
        if ref is not None:
            return _strings_from_value(ref, constants)
        return set()
    if isinstance(node, (ast.Tuple, ast.List)):
        out = set()
        for elt in node.elts:
            out |= _strings_from_value(elt, constants)
        return out
    return set()


def _module_constants(tree):
    constants = {}
    for stmt in tree.body:
        if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
            continue
        target = stmt.targets[0]
        if isinstance(target, ast.Name):
            constants[target.id] = stmt.value
    return constants


def _lcm_class_candidates(strings):
    return {s for s in strings if _LCM_CLASS_SHAPE.match(s)}


def extract_lcm_class_names(path):
    """Return sorted LCM class-name literals used as discriminators/resolvers."""
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    constants = _module_constants(tree)
    found = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            fname = None
            if isinstance(func, ast.Attribute):
                fname = func.attr
            elif isinstance(func, ast.Name):
                fname = func.id
            if fname in _RESOLVE_CALLEES and len(node.args) >= 2:
                found |= _lcm_class_candidates(
                    _strings_from_value(node.args[1], constants))

        if isinstance(node, ast.Compare) and node.comparators:
            if _is_classname_accessor(node.left):
                for comp in node.comparators:
                    found |= _lcm_class_candidates(
                        _strings_from_value(comp, constants))
            for op, comp in zip(node.ops, node.comparators):
                if isinstance(op, ast.In) and _is_classname_accessor(node.left):
                    found |= _lcm_class_candidates(
                        _strings_from_value(comp, constants))

    # Module- and class-level tuple/dict literals that map kind -> LCM class.
    for stmt in tree.body:
        _collect_assign_literals(stmt, constants, found)
        if isinstance(stmt, ast.ClassDef):
            for inner in stmt.body:
                _collect_assign_literals(inner, constants, found)

    return sorted(found)


def unknown_class_names(names, interfaces):
    bad = []
    for name in names:
        if name in _ABSTRACT_CLASS_NAMES:
            continue
        if f"I{name}" in interfaces:
            continue
        bad.append(name)
    return bad


@pytest.fixture(scope="module")
def baseline_interfaces():
    return _load_baseline_interfaces()


def _operations_modules():
    return sorted(GRAMMAR_OPS_DIR.glob(OPERATIONS_GLOB))


class TestGrammarLcmClassNamesContract:
    def test_baseline_snapshot_present(self):
        assert BASELINE_PATH.is_file()

    @pytest.mark.parametrize("path", _operations_modules(), ids=lambda p: p.name)
    def test_operations_class_names_in_baseline(self, baseline_interfaces, path):
        names = extract_lcm_class_names(path)
        bad = unknown_class_names(names, baseline_interfaces)
        assert not bad, (
            f"{path.relative_to(REPO_ROOT)}: class names not in "
            f"liblcm_baseline.json: {bad}; all extracted: {names}"
        )

    def test_extracted_set_covers_issue_960_checklist(self, baseline_interfaces):
        """Sanity: known-good names from the #960 / #931 review are extracted."""
        paths = {
            p.name: extract_lcm_class_names(p)
            for p in _operations_modules()
        }
        merged = {n for names in paths.values() for n in names}
        for required in (
            "FsFeatStruc",
            "FsSymFeatVal",
            "FsClosedFeature",
            "FsComplexFeature",
            "PhNCSegments",
            "PhNCFeatures",
            "MoEndoCompound",
            "MoExoCompound",
            "MoInflAffixTemplate",
            "MoAdhocProhibGr",
            "MoMorphAdhocProhib",
            "MoAlloAdhocProhib",
        ):
            assert required in merged, f"scanner missed {required!r} in {paths}"

    def test_scanner_flags_invented_prohibition_names(self, baseline_interfaces):
        sample = '''
class X:
    def m(self):
        if x.ClassName in ("MoAdhocProhibMorph", "MoAdhocProhibAllomorph"):
            pass
        self._Resolve(hvo, "MoMorphAdhocProhib")
'''
        tree = ast.parse(sample)
        constants = _module_constants(tree)
        found = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare) and _is_classname_accessor(node.left):
                for comp in node.comparators:
                    found |= _lcm_class_candidates(
                        _strings_from_value(comp, constants))
        bad = unknown_class_names(sorted(found), baseline_interfaces)
        assert "MoAdhocProhibMorph" in bad
        assert "MoAdhocProhibAllomorph" in bad
        assert "MoMorphAdhocProhib" not in bad