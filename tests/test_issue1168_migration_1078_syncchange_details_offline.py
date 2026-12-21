"""
Offline ratchet for #1168: #1078 create SyncChange.details in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1078 heading", "issue #1078"),
    ("details translation_guid_replacements key", '"translation_guid_replacements"'),
    ("details_for_last helper", "details_for_last_translation_guid_replacements"),
    ("SyncEngine.sync path", "SyncEngine.sync"),
    ("SelectiveImport path", "import_new_objects"),
    ("HierarchicalImporter path", "HierarchicalImporter"),
    ("per-object audit", "change.details"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1046 pointer", "#1046"),
    ("offline #1078 ratchet pointer", "test_issue1078_import_create_syncchange_guid_offline"),
)


def test_migration_guide_documents_1078_create_syncchange_details():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1168 / #1078 create-details "
        f"fragments: {missing}"
    )