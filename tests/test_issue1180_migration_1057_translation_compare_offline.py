"""
Offline ratchet for #1180: #1057 translation-row compare helpers in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1057 heading", "issue #1057"),
    ("guid_only_keys", "guid_only_keys"),
    ("tuple items loop", "for name, (a, b) in diff.items()"),
    ("translation_rows_equal_modulo_guid import", "translation_rows_equal_modulo_guid"),
    ("compareto_has_substantive_differences", "compareto_has_substantive_differences"),
    ("sibling #1148 pointer", "#1148"),
    ("sibling #1122 pointer", "#1122"),
    ("#995 pointer", "#995"),
    ("#1007 pointer", "#1007"),
    ("#1082 pointer", "#1082"),
    ("offline #995 ratchet", "test_issue995_example_compareto_offline"),
)


def test_migration_guide_documents_1057_translation_compare_helpers():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1057 translation-row "
        f"compare migration fragments: {missing}"
    )