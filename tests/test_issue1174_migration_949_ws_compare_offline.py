"""
Offline ratchet for #1174: #949 / #976 cross-project WS compare in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #949 heading", "issues #949 / #976"),
    ("default writing system problem", "whose default analysis"),
    ("read_source_alternatives path", "_read_source_alternatives"),
    ("FieldMatchStrategy surface", "FieldMatchStrategy"),
    ("ws_map example", "ws_map"),
    ("engine.compare example", "engine.compare"),
    ("sibling #1114 pointer", "#1114"),
    ("sibling #1074 pointer", "#1074"),
    ("offline #949 test pointer", "test_diff_match_writing_systems_949"),
)


def test_migration_guide_documents_949_ws_compare():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1174 / #949 / #976 "
        f"cross-project writing-system compare fragments: {missing}"
    )