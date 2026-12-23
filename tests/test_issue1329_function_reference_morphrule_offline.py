#
#   test_issue1329_function_reference_morphrule_offline.py
#
#   Offline ratchet for #1329: FUNCTION_REFERENCE documents MorphRuleOperations
#   (replaces Phase 5 stub).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 5: Morphology Type & Rule Operations"
_SECTION_END = "## Phase 6: Example Sentences & Pictures"

_REQUIRED_FRAGMENTS = (
    "project.MorphRules.GetAll()",
    "issue **#449**",
    "project.MorphRules.GetAllCompoundRules()",
    "project.MorphRules.GetAllAffixTemplates()",
    "project.MorphRules.GetAllAdhocCoProhibitions()",
    "project.MorphRules.CreateCompoundRule(name, endocentric=True, description=None)",
    "project.MorphRules.CreateAffixTemplate(pos_or_hvo, name, description=None)",
    "project.MorphRules.CreateAdhocProhibition(kind, items=None",
    "#935",
    "project.MorphRules.MoveAffixTemplate(pos_or_hvo, template_or_hvo, new_index)",
    "project.MorphRules.ReorderAffixTemplates(pos_or_hvo, ordered_templates)",
    "project.MorphRules.Duplicate(item_or_hvo, insert_after=True, deep=True)",
    "#646",
    "project.MorphRules.GetSyncableProperties(item, include_stored_inactive=False)",
    "#251",
    "#874",
    "project.MorphRules.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)",
    "project.MorphRules.CompareTo(item1, item2, ops1=None, ops2=None)",
    "differences_dict",
)

_BANNED_IN_SECTION = (
    "not fully read",
    "Detailed method signatures require reading MorphRuleOperations.py",
)


def _morphrule_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    morph_start = block.index("### MorphRuleOperations")
    return block[morph_start:]


def test_function_reference_morphrule_1329_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _morphrule_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE MorphRuleOperations section missing "
        f"#1329 fragments: {missing}"
    )
    for banned in _BANNED_IN_SECTION:
        assert banned not in section, (
            f"FUNCTION_REFERENCE MorphRuleOperations still contains stub text: {banned!r}"
        )