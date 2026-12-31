#
#   test_issue1665_scrnote_create_begin_object_live.py
#
#   Live verification for issue #1665 ScrNote Create paragraph anchor.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1665_"


def _first_book_section_para(sandbox):
    for book in sandbox.ScrBooks.GetAll():
        for section in sandbox.ScrSections.GetAll(book):
            paras = list(sandbox.ScrTxtParas.GetAll(section))
            if paras:
                return book, section, paras[0]
    return None, None, None


@pytest.mark.requires_live_project
class TestIssue1665ScrNoteCreateBeginObject:
    """Create must set IScrScriptureNote.BeginObjectRA to the paragraph."""

    @pytest.mark.live_phase("ScrNoteOperations", "write")
    def test_create_sets_begin_object_ra_to_paragraph(self, target_sandbox):
        sandbox = target_sandbox
        if not sandbox.writeEnabled:
            pytest.skip("sandbox is read-only")

        book, _section, para = _first_book_section_para(sandbox)
        if para is None:
            pytest.skip("target sandbox has no Scripture paragraph")

        note = None
        try:
            note = sandbox.ScrNotes.Create(
                book,
                para,
                f"{TEST_PREFIX}anchor gate",
            )
            assert note is not None
            assert hasattr(note, "BeginObjectRA")
            assert note.BeginObjectRA is not None
            assert note.BeginObjectRA.Hvo == para.Hvo
        finally:
            if note is not None:
                sandbox.ScrNotes.Delete(note)