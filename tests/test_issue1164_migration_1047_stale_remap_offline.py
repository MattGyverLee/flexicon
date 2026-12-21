"""
Offline ratchet for #1164: #1047 stale translation Guid remap discard in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1047 heading", "issue #1047"),
    ("begin_per_object_translation_guid_capture", "begin_per_object_translation_guid_capture"),
    ("TakeLastTranslationGuidReplacements", "TakeLastTranslationGuidReplacements"),
    ("stale ops remap", "stale"),
    ("GetTranslationGuidReplacements", "GetTranslationGuidReplacements"),
    ("sibling #1114 pointer", "#1114"),
    ("live regression pointer", "test_issue1046_1047_translation_guid_live"),
)


def test_migration_guide_documents_1047_stale_remap_discard():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1164 / #1047 stale-remap "
        f"fragments: {missing}"
    )