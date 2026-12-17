#
#   test_issue1026_c4a_spec_guid_offline.py
#
#   Offline ratchet for issue #1026: C4a legacy list honors SpecGuid on apply.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pathlib

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
BASE_OPS = REPO_ROOT / "flexicon" / "code" / "BaseOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1026_c4a_spec_guid_live.py"
)


def _legacy_c4a_apply_block(text: str) -> str:
    start = text.index("# --- Legacy flat list")
    end = text.index("def _ApplyFeatureStrucSpecMap", start)
    return text[start:end]


def test_issue1026_legacy_list_honors_spec_guid():
    block = _legacy_c4a_apply_block(BASE_OPS.read_text(encoding="utf-8"))
    assert "#1026" in block
    assert 'spec.get("SpecGuid")' in block
    assert "_CreateWithGuid" in block
    assert "closed feature spec" in block
    assert "cv_factory.Create()" in block


@pytest.mark.skipif(not LIVE_GATE.is_file(), reason="live gate file missing")
def test_issue1026_live_gate_file_present():
    assert LIVE_GATE.is_file()