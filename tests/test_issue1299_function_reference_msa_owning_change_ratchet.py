#
#   test_issue1299_function_reference_msa_owning_change_ratchet.py
#
#   Pins MSAOperations GetOwningEntry and ChangeAffixVariant catalog rows
#   in docs/FUNCTION_REFERENCE.md (issue #1299).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### MSAOperations (`project.MSA`)"
_SECTION_END = "### PhonologicalRuleOperations (`project.PhonRules`)"

_REQUIRED_FRAGMENTS = (
    ("GetOwningEntry heading", "#### `project.MSA.GetOwningEntry(msa_or_hvo)`"),
    ("GetOwningEntry OwnerOfClass", "OwnerOfClass(ILexEntryTags.kClassId)"),
    ("GetOwningEntry #581", "issue **#581**"),
    ("ChangeAffixVariant heading", "#### `project.MSA.ChangeAffixVariant(msa, target_kind)`"),
    ("ChangeAffixVariant target_kind", '"infl"` | `"deriv"` | `"unclassified"'),
    ("ChangeAffixVariant #449 wrapper", "issue **#449**"),
    ("ChangeAffixVariant RemoveOrphaned", "project.MSA.RemoveOrphaned"),
    ("ChangeAffixVariant #206", "issue **#206**"),
)


def _msa_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_msa_getowningentry_changeaffixvariant_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _msa_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md MSAOperations section is missing "
        f"required #1299 fragments: {missing}"
    )