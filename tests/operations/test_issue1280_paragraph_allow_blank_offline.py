#
#   test_issue1280_paragraph_allow_blank_offline.py
#
#   Offline ratchet for issue #1280: opt-in verbatim blank paragraph Create.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PARAGRAPH_OPS = (
    REPO_ROOT / "flexicon" / "code" / "TextsWords" / "ParagraphOperations.py"
)
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1280_paragraph_allow_blank_live.py"
)


def _create_block(text: str) -> str:
    start = text.index("def Create(self, text_or_hvo, content")
    next_def = text.find("\n    @OperationsMethod", start + 1)
    if next_def == -1:
        next_def = text.find("\n    def _RejectBlankContentUnlessAllowed", start + 1)
    return text[start:next_def] if next_def != -1 else text[start:]


def test_issue1280_create_exposes_allow_blank_kwarg():
    source = PARAGRAPH_OPS.read_text(encoding="utf-8")
    assert "allow_blank=False" in source
    block = _create_block(source)
    assert "allow_blank=allow_blank" in block
    assert "_RejectBlankContentUnlessAllowed" in block


def test_issue1280_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1280"
    body = LIVE_GATE.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "allow_blank=True" in body