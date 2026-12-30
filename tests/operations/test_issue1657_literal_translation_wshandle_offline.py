#
#   test_issue1657_literal_translation_wshandle_offline.py
#
#   Offline ratchet for issue #1657: literal-translation getters/setters must
#   use ExampleOperations.__WSHandle (analysis default), not the missing
#   __WSHandleAnalysis helper.
#
#   Copyright 2026
#

from pathlib import Path

import pytest

PY = (
    Path(__file__).resolve().parents[2]
    / "flexicon"
    / "code"
    / "Lexicon"
    / "ExampleOperations.py"
)


@pytest.fixture(autouse=True)
def _require_source():
    if not PY.is_file():
        pytest.skip(f"Missing {PY}")


def _method_block(text: str, name: str, end_marker: str) -> str:
    block_start = text.index(f"def {name}(")
    block_end = text.index(end_marker, block_start)
    return text[block_start:block_end]


def test_getliteraltranslation_uses_wshandle_helper():
    text = PY.read_text(encoding="utf-8")
    block = _method_block(
        text,
        "GetLiteralTranslation",
        "\n    @OperationsMethod\n    def SetLiteralTranslation",
    )
    assert "self.__WSHandle(wsHandle)" in block
    assert "__WSHandleAnalysis" not in block


def test_setliteraltranslation_uses_wshandle_helper():
    text = PY.read_text(encoding="utf-8")
    block = _method_block(
        text,
        "SetLiteralTranslation",
        "\n    @OperationsMethod\n    def GetDoNotPublishIn",
    )
    assert "self.__WSHandle(wsHandle)" in block
    assert "__WSHandleAnalysis" not in block
    assert "LiteralTranslation.set_String(wsHandle, mkstr)" in block