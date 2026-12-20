#
#   test_issue1224_migration_954_hierarchical_importer_errors_offline.py
#
#   Offline ratchet for #1224: HierarchicalImporter error classification in MIGRATION_GUIDE.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("HierarchicalImporter heading", "HierarchicalImporter import errors"),
    ("is_import_data_error", "is_import_data_error"),
    ("IMPORT_DATA_ERRORS", "IMPORT_DATA_ERRORS"),
    ("no __cause__ unwrap", "__cause__"),
    ("issue #934", "issue #934"),
    ("FP_RuntimeError typing", "FP_RuntimeError"),
    ("offline test pointer", "test_importer_resolver_933_934_927.py"),
)


def test_migration_guide_documents_954_hierarchical_importer_errors():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1224 / #954 HierarchicalImporter fragments: "
        f"{missing}"
    )