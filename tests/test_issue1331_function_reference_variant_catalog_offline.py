#
#   test_issue1331_function_reference_variant_catalog_offline.py
#
#   Offline ratchet for #1331: FUNCTION_REFERENCE documents VariantOperations
#   with correct API names, sync catalog, and Phase 8 pointer.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 10: Variant Forms & Discourse"
_SECTION_END = "## Phase 11: Allomorphs, Media, Persons & Agents"

_REQUIRED_FRAGMENTS = (
    "project.Variants.GetAll(entry_or_hvo=None)",
    "project.Variants.Create(entry_or_hvo, variant_form, variant_type, wsHandle=None)",
    "issue **#165**",
    "project.Variants.Duplicate(item_or_hvo, insert_after=True, deep=False)",
    "issue **#597**",
    "project.Variants.GetType(variant_or_hvo)",
    "project.Variants.SetType(variant_or_hvo, variant_type)",
    "project.Variants.GetForm(variant_or_hvo, wsHandle=None)",
    "project.Variants.GetComponentLexemes(variant_or_hvo)",
    "project.Variants.AddComponentLexeme(variant_or_hvo, entry_or_hvo)",
    "project.Variants.RemoveComponentLexeme(variant_or_hvo, entry_or_hvo)",
    "project.Variants.GetOwningEntry(variant_or_hvo)",
    "project.Variants.GetVariantCount(entry_or_hvo)",
    "project.Variants.GetSyncableProperties(item, include_stored_inactive=False)",
    "project.Variants.ApplySyncableProperties(item, props, ws_map=None, fill_gaps=False)",
    "project.Variants.CompareTo(item1, item2, ops1=None, ops2=None)",
    "project.Variants.GetAllTypes()",
    "project.Variants.GetTypeSyncableProperties(entry_type_or_hvo)",
    "issue **#251**",
    "issue **#826**",
    "issue **#768**",
)

_BANNED_IN_SECTION = (
    "GetVariantType",
    "GetComponentEntries",
    "AddComponentEntry",
    "file not fully read",
)


def _variant_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    variant_start = block.index("### VariantOperations")
    return block[variant_start:]


def test_function_reference_variant_catalog_1331_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    assert "See **Phase 10: Variant Forms & Discourse** for the `project.Variants` catalog." in text
    section = _variant_section(text)
    missing = [frag for frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE VariantOperations section missing "
        f"#1331 fragments: {missing}"
    )
    for banned in _BANNED_IN_SECTION:
        assert banned not in section, (
            "FUNCTION_REFERENCE VariantOperations section still contains "
            f"legacy/stub wording: {banned!r}"
        )