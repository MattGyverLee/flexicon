#
#   test_issue1220_migration_960_grammar_classname_offline.py
#
#   Offline ratchet for #1220: #960 Grammar ClassName contract in MIGRATION_GUIDE.
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #960 heading", "issue #960"),
    ("contract test name", "test_grammar_lcm_class_names_contract.py"),
    ("baseline snapshot", "liblcm_baseline.json"),
    ("abstract MoAdhocProhib", "MoAdhocProhib"),
    ("FsOpenFeature removal", "FsOpenFeature"),
    ("feat defn tuple", "_FEAT_DEFN_CLASSES"),
    ("InflectionFeatureOperations", "InflectionFeatureOperations"),
    ("PhonFeatureOperations", "PhonFeatureOperations"),
    ("issue #923 class", "#923"),
)


def test_migration_guide_documents_960_grammar_classname_contract():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md is missing required #1220 / #960 fragments: "
        f"{missing}"
    )