"""
Offline ratchet for #1170: #1074 CompareTo ws_map in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1074 heading", "issue #1074"),
    ("DiffEngine CompareTo path", "DiffEngine._compare_objects"),
    ("Operations.CompareTo path", "Operations.CompareTo"),
    ("ws_map filter note", "_same_value"),
    ("TranslationsOC row handling", "TranslationsOC"),
    ("SyncEngine.compare example", "engine.compare"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1122 pointer", "#1122"),
    ("offline #1074 ratchet pointer", "test_diff_compareto_ws_map_1074"),
)


def test_migration_guide_documents_1074_compareto_ws_map():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1170 / #1074 CompareTo ws_map "
        f"fragments: {missing}"
    )