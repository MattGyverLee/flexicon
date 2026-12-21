"""
Offline ratchet for #1162: #826 grammar/entry-type sync slice in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #826 slice heading", "#826 slice #872-#882"),
    ("StrucChange", "StrucChange"),
    ("Adjacency", "Adjacency"),
    ("LexEntryType multistrings", "ReverseAbbr"),
    ("GetTypeSyncableProperties", "GetTypeSyncableProperties"),
    ("sibling changelog pointer", "#1104"),
    ("issue #872", "#872"),
    ("issue #882", "#882"),
)


def test_migration_guide_documents_826_sync_field_slice():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1162 / #826 sync-field "
        f"fragments: {missing}"
    )