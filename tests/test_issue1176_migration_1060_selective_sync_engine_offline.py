"""
Offline ratchet for #1176: #1060 SelectiveImport sync_engine in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1060 heading", "issue #1060"),
    ("optional sync_engine", "sync_engine"),
    ("default pair engine", "SyncEngine(source, target)"),
    ("result map", "result.translation_guid_replacements"),
    ("importer.sync_engine compare", "selector.sync_engine.compare"),
    ("shared engine constructor", "SelectiveImport(source, target, sync_engine=engine)"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1168 pointer", "#1168"),
    ("sibling #1046 via #1166", "#1166"),
    ("offline #1060 behaviour ratchet", "test_issue1060_selective_import_guid_offline"),
)


def test_migration_guide_documents_1060_selective_sync_engine():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1176 / #1060 selective-import "
        f"fragments: {missing}"
    )