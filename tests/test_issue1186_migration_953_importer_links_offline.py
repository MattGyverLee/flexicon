"""
Offline ratchet for #1186: #953 hierarchical import sense relinking in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #953 heading", "issue #953"),
    ("MSA create stem/infl", "CreateStem"),
    ("SetGrammaticalInfo shared MSA", "SetGrammaticalInfo"),
    ("AddSemanticDomain", "AddSemanticDomain"),
    ("GUID resolution rule", "same GUID"),
    ("OWNERSHIP dependency", "OWNERSHIP"),
    ("not carried inflection class", "inflection class"),
    ("sibling #962 validation", "#962"),
    ("sibling #954 pointer", "#954"),
    ("live evidence path", "962-953-954-importer-links"),
    ("offline test module", "test_importer_962_953_954"),
    ("sibling #1114 pointer", "#1114"),
)


def test_migration_guide_documents_953_importer_sense_relinking():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1186 / #953 importer relink "
        f"fragments: {missing}"
    )