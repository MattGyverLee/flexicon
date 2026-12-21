"""
Offline ratchet for #1178: #985 translation Guid-stable apply in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #985 heading", "issue #985"),
    ("GetSyncableProperties Guid export", '"Guid" in row'),
    ("ApplySyncableProperties match", "ApplySyncableProperties"),
    ("same-project strip Guid", 'row.pop("Guid", None)'),
    ("FP_ParameterError clash", "FP_ParameterError"),
    ("sibling #1140 pointer", "#1140"),
    ("sibling #1148 pointer", "#1148"),
    ("sibling #1114 pointer", "#1114"),
    ("guid_only_keys pointer", "guid_only_keys"),
    ("offline #985 behaviour ratchet", "test_issue985_986_translations_offline"),
)


def test_migration_guide_documents_985_translation_guid_stable_apply():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1178 / #985 translation Guid "
        f"fragments: {missing}"
    )