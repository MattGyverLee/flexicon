"""
Offline ratchet for #1190: #1051 HierarchicalImporter default sync_engine in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1051 heading", "issue #1051"),
    ("importer.sync_engine", "importer.sync_engine"),
    ("default SyncEngine", "SyncEngine(source, target)"),
    ("shared engine parameter", "sync_engine=engine"),
    ("offline ratchet #1051", "test_issue1051_importer_sync_engine_offline"),
    ("sync test module", "test_sync_engine_translation_guid_remap"),
    ("hierarchical demo", "hierarchical_import_demo.py"),
    ("sync hierarchical demo", "sync_hierarchical_demo.py"),
    ("cumulative map note", "cumulative"),
)


def test_migration_guide_documents_1051_hierarchical_importer_sync_engine():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1190 / #1051 HierarchicalImporter "
        f"sync_engine fragments: {missing}"
    )