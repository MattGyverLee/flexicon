"""
Offline ratchet for #1166: #1046 importer translation Guid remap reach in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1046 heading", "issue #1046"),
    ("SyncResult.translation_guid_replacements", "SyncResult.translation_guid_replacements"),
    ("sync_engine.translation_guid_replacements", "sync_engine.translation_guid_replacements"),
    ("import_with_dependencies", "import_with_dependencies"),
    ("import_new_objects", "import_new_objects"),
    ("no private finalize", "_finalize_translation_guid_replacements"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1047 pointer", "#1047"),
    ("live regression pointer", "test_issue1046_1047_translation_guid_live"),
    ("offline #1052 pointer", "test_issue1052_translation_guid_hardening_offline"),
)


def test_migration_guide_documents_1046_importer_remap_reach():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1166 / #1046 importer-remap "
        f"fragments: {missing}"
    )