#
#   test_issue1665_scrnote_create_begin_object_offline.py
#
#   Issue #1665: ScrNoteOperations.Create must set BeginObjectRA to paragraph.
#
#   Copyright 2026
#

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCRNOTE_OPS = REPO_ROOT / "flexicon" / "code" / "Scripture" / "ScrNoteOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1665_scrnote_create_begin_object_live.py"
)


def _create_method_block() -> str:
    text = SCRNOTE_OPS.read_text(encoding="utf-8")
    block = text.split("def Create(self, book_or_hvo, paragraph_or_hvo, text, type=", 1)[1]
    return block.split("\n    def ", 1)[0]


def test_issue1665_create_sets_begin_object_ra_after_notesos_add():
    block = _create_method_block()
    assert "annotations.NotesOS.Add(new_note)" in block
    add_idx = block.index("annotations.NotesOS.Add(new_note)")
    anchor = block[add_idx : add_idx + 400]
    assert "BeginObjectRA" in anchor
    assert "new_note.BeginObjectRA = paragraph" in block
    assert '_Resolve(paragraph_or_hvo, "ScrTxtPara")' in block


def test_issue1665_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1665"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "BeginObjectRA" in text
    assert "requires_live_project" in text