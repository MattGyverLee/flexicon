"""
Offline ratchet for #1218: #967 ad hoc prohibition Name/Description in MIGRATION_GUIDE.
"""

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #967 heading", "issue #967"),
    ("morpheme type", "MoMorphAdhocProhib"),
    ("allomorph type", "MoAlloAdhocProhib"),
    ("grammatical type", "MoAdhocProhibGr"),
    ("GetName empty string", '# ""'),
    ("SetName no-op", "no-op, not an error"),
    ("SetDescription no-op", "SetDescription(morph_prohib"),
    ("offline behaviour lock", "test_issue967_adhoc_prohibition_name_offline"),
    ("live evidence pointer", "specs/issue-967/evidence/live-967.md"),
    ("sibling #937 cross-ref", "#937"),
)


def test_migration_guide_documents_967_adhoc_prohibition_name_description():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1218 / #967 fragments: "
        f"{missing}"
    )