#
#   test_issue1650_lexsense_makestring_offline.py
#
#   Offline ratchet for issue #1650: SetGloss / SetDefinition MakeString path.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Lexicon" / "LexSenseOperations.py"


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def _method_block(text: str, name: str, end_marker: str) -> str:
    block_start = text.index(f"def {name}(")
    block_end = text.index(end_marker, block_start)
    return text[block_start:block_end]


def test_setgloss_uses_makestring_before_set_string():
    text = PY.read_text(encoding="utf-8")
    block = _method_block(
        text,
        "SetGloss",
        "\n    @OperationsMethod\n    def GetDefinition",
    )
    assert "_EnsureWriteEnabled()" in block
    assert "TsStringUtils.MakeString" in block
    assert "Gloss.set_String(wsHandle, mkstr)" in block
    assert "Gloss.set_String(wsHandle, text)" not in block


def test_setdefinition_uses_makestring_before_set_string():
    text = PY.read_text(encoding="utf-8")
    block = _method_block(
        text,
        "SetDefinition",
        "\n    @OperationsMethod\n    def GetDefinitionOrGloss",
    )
    assert "_EnsureWriteEnabled()" in block
    assert "TsStringUtils.MakeString" in block
    assert "Definition.set_String(wsHandle, mkstr)" in block
    assert "Definition.set_String(wsHandle, text)" not in block