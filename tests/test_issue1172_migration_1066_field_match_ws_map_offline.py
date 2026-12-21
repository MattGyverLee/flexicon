"""
Offline ratchet for #1172: #1066 FieldMatchStrategy ws_map in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1066 heading", "issue #1066"),
    ("FieldMatchStrategy surface", "FieldMatchStrategy"),
    ("compare-level ws_map", "ws_map"),
    ("engine.compare example", "engine.compare"),
    ("explicit strategy map wins", "Explicit strategy map"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1074 pointer", "#1074"),
    ("offline #1066 ratchet pointer", "test_issue1066_field_match_ws_map_offline"),
)


def test_migration_guide_documents_1066_field_match_ws_map():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1172 / #1066 FieldMatchStrategy "
        f"ws_map fragments: {missing}"
    )