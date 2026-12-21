#
#   test_issue1222_migration_flexlibs2_offline.py
#
#   Offline ratchet for #1222: flexlibs2 alias removal guidance in MIGRATION_GUIDE.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #240 heading", "issue #240"),
    ("v5 boundary", "v5.0.0"),
    ("flexlibs2 package name", "flexlibs2"),
    ("flexicon replacement", "import flexicon"),
    ("identity preservation", "same module object"),
    ("deprecation warning", "DeprecationWarning"),
    ("alias ratchet test", "test_flexlibs2_alias_ratchet.py"),
    ("fail-fast flag", "error::DeprecationWarning"),
)


def test_migration_guide_documents_flexlibs2_v5_removal():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1222 / #240 fragments: "
        f"{missing}"
    )