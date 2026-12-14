#
#   test_adhoc_prohibition_contract.py
#
#   Class: TestAdhocProhibitionContract
#          Offline contract guard for issue #937: every LCM class name and
#          member the AdhocProhibition wrapper, ProhibitionCollection and
#          docs/USAGE_PROHIBITIONS.md use must exist on the real interfaces
#          in tests/contract/snapshots/liblcm_baseline.json. The wrapper was
#          written against invented members (FeatureRA, MorphemeRA,
#          ProhibitedMorphemeRA, ...) and mock-only tests could not see it.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import ast
import json
import pathlib
import re

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
BASELINE_PATH = REPO_ROOT / "tests" / "contract" / "snapshots" / "liblcm_baseline.json"
WRAPPER_PATH = REPO_ROOT / "flexicon" / "code" / "Grammar" / "adhoc_prohibition.py"
SCANNED_FILES = (
    WRAPPER_PATH,
    REPO_ROOT / "flexicon" / "code" / "Grammar" / "prohibition_collection.py",
    REPO_ROOT / "docs" / "USAGE_PROHIBITIONS.md",
)

PROHIBITION_INTERFACES = ("IMoAdhocProhibGr", "IMoMorphAdhocProhib", "IMoAlloAdhocProhib")

# "MoAdhocProhib" is the abstract base class: it has no interface entry in
# the baseline (only the three concrete interfaces are reflected).
_ABSTRACT_CLASS_NAMES = {"MoAdhocProhib"}

# Dotted members on objects other than the prohibitions themselves.
# Key: member name. Value: reason it is allowed without a baseline entry.
_FOREIGN_MEMBER_ALLOWLIST = {
    "AdhocCoProhibitionsOC": (
        "IMoMorphData.AdhocCoProhibitionsOC owns the prohibitions; IMoMorphData "
        "is not in the baseline, and the member is exercised live by the #923, "
        "#935 and #937 live tests."
    ),
}

# `.NameRA` / `.NameRS` / `.NameOC` / `.NameOA` / `.NameOS` -- dotted LCM
# reference/owning members, the shape every invented member had.
_DOTTED_MEMBER_RE = re.compile(r"\.([A-Z][A-Za-z]*(?:RA|RS|OC|OA|OS))\b")
_CLASS_NAME_LITERAL_RE = re.compile(r"""["'](Mo[A-Za-z]*Prohib[A-Za-z]*)["']""")


def _load_baseline():
    return json.loads(BASELINE_PATH.read_text(encoding="utf-8"))["types"]


def _interface_members(types, interface):
    return set(types[interface]["properties"])


def unknown_dotted_members(text, types):
    """Return dotted RA/RS/OC/OA/OS members in ``text`` that no prohibition
    interface has and that are not allowlisted, as a sorted list."""
    known = set()
    for interface in PROHIBITION_INTERFACES:
        known |= _interface_members(types, interface)
    found = set(_DOTTED_MEMBER_RE.findall(text))
    return sorted(found - known - set(_FOREIGN_MEMBER_ALLOWLIST))


def unknown_class_names(text, types):
    """Return quoted Mo*Prohib* class-name literals in ``text`` with no
    ``I<name>`` interface in the baseline, as a sorted list."""
    found = set(_CLASS_NAME_LITERAL_RE.findall(text))
    return sorted(
        name for name in found
        if name not in _ABSTRACT_CLASS_NAMES and f"I{name}" not in types
    )


@pytest.fixture(scope="module")
def types():
    return _load_baseline()


class TestAdhocProhibitionContract:
    def test_prohibition_interfaces_present_in_baseline(self, types):
        for interface in PROHIBITION_INTERFACES:
            assert types.get(interface, {}).get("found"), interface

    def test_member_map_matches_baseline(self, types):
        from flexicon.code.Grammar.adhoc_prohibition import PROHIBITION_MEMBERS

        assert set(PROHIBITION_MEMBERS) == {i[1:] for i in PROHIBITION_INTERFACES}
        for class_name, members in PROHIBITION_MEMBERS.items():
            missing = set(members) - _interface_members(types, f"I{class_name}")
            assert not missing, f"I{class_name} has no {sorted(missing)}"

    def test_item_members_are_in_member_map(self):
        from flexicon.code.Grammar.adhoc_prohibition import (
            PROHIBITION_MEMBERS, _ITEM_MEMBERS,
        )

        for class_name, members in _ITEM_MEMBERS.items():
            assert set(members) <= set(PROHIBITION_MEMBERS[class_name]), class_name

    def test_wrapper_reads_only_mapped_members(self):
        """Every ``self._concrete.<X>`` in the wrapper is in the member map."""
        from flexicon.code.Grammar.adhoc_prohibition import PROHIBITION_MEMBERS

        allowed = {m for members in PROHIBITION_MEMBERS.values() for m in members}
        tree = ast.parse(WRAPPER_PATH.read_text(encoding="utf-8"))
        read = set()
        for node in ast.walk(tree):
            if (isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Attribute)
                    and node.value.attr == "_concrete"
                    and isinstance(node.value.value, ast.Name)
                    and node.value.value.id == "self"):
                read.add(node.attr)
        assert read, "scanner found no self._concrete reads; check the AST walk"
        assert read <= allowed, f"unmapped members read: {sorted(read - allowed)}"

    @pytest.mark.parametrize("path", SCANNED_FILES, ids=lambda p: p.name)
    def test_dotted_members_exist(self, types, path):
        text = path.read_text(encoding="utf-8")
        assert unknown_dotted_members(text, types) == []

    @pytest.mark.parametrize("path", SCANNED_FILES, ids=lambda p: p.name)
    def test_class_name_literals_exist(self, types, path):
        text = path.read_text(encoding="utf-8")
        assert unknown_class_names(text, types) == []

    def test_scanner_catches_the_pre_937_members(self, types):
        """Negative control: the old invented members are flagged."""
        old = (
            "prohib.FeatureRA; prohib.MorphemeRA; prohib.ProhibitedMorphemeRA; "
            "prohib.AllomorphRA; prohib.ProhibitedAllomorphRA; "
            "prohib.FeatureValueRA; prohib.ProhibitedFeatureValueRA; "
            "x == 'MoAdhocProhibMorph' or x == 'MoAdhocProhibAllomorph'"
        )
        assert unknown_dotted_members(old, types) == [
            "AllomorphRA", "FeatureRA", "FeatureValueRA", "MorphemeRA",
            "ProhibitedAllomorphRA", "ProhibitedFeatureValueRA",
            "ProhibitedMorphemeRA",
        ]
        assert unknown_class_names(old, types) == [
            "MoAdhocProhibAllomorph", "MoAdhocProhibMorph",
        ]
