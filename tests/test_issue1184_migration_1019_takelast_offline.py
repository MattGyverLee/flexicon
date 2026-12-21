"""
Offline ratchet for #1184: #1019 TakeLast vs GetLast translation Guid remaps in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #1019 heading", "issue #1019"),
    ("GetLastTranslationGuidReplacements", "GetLastTranslationGuidReplacements"),
    ("TakeLastTranslationGuidReplacements", "TakeLastTranslationGuidReplacements"),
    ("merge consumes TakeLast", "TakeLast"),
    ("SyncResult cumulative map", "translation_guid_replacements"),
    ("merger per-update API", "GetLastUpdateTranslationGuidReplacements"),
    ("sibling #1134 pointer", "#1134"),
    ("sibling #1114 pointer", "#1114"),
    ("#1047 stale discard", "#1047"),
    ("offline #1019 behaviour ratchet", "test_issue1019_translation_guid_stale_offline"),
)


def test_migration_guide_documents_1019_takelast_translation_guid_remap():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1184 / #1019 TakeLast "
        f"fragments: {missing}"
    )