"""
Offline ratchet for #1188: #937 AdhocProhibition wrapper surface in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #937 heading", "issue #937"),
    ("ProhibitionCollection", "ProhibitionCollection"),
    ("items property", "prohib.items"),
    ("removed fictional members", "MorphemeRA"),
    ("contract test pointer", "test_adhoc_prohibition_contract"),
    ("usage guide pointer", "USAGE_PROHIBITIONS.md"),
    ("sibling #967 GetName", "#967"),
    ("GetName empty string note", '# ""'),
    ("SetName no-op note", "no-op, not an error"),
)


def test_migration_guide_documents_937_adhoc_prohibition_wrapper():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1188 / #937 AdhocProhibition "
        f"fragments: {missing}"
    )