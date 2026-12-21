"""
Offline ratchet for #1182: homograph NOT_COPIED merge/compare in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #941 NOT_COPIED", "NOT_COPIED"),
    ("issue #1037 Variant homograph", "#1037"),
    ("issue #1086 Variant merge apply", "#1086"),
    ("issue #1096 compare gate", "#1096"),
    ("compareto_has_merge_actionable_differences", "compareto_has_merge_actionable_differences"),
    ("VariantOperations actionable homograph", "VariantOperations"),
    ("sibling #1122 pointer", "#1122"),
    ("sibling #1120 pointer", "#1120"),
    ("LexEntry homograph-only drift example", "HomographNumber differs"),
    ("offline #1096 ratchet name", "test_issue1096_lexentry_homograph_compare_offline"),
)


def test_migration_guide_documents_homograph_not_copied_merge_compare():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1182 homograph NOT_COPIED "
        f"fragments: {missing}"
    )