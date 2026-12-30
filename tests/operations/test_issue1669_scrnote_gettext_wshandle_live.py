#
#   test_issue1669_scrnote_gettext_wshandle_live.py
#
#   Live verification for issue #1669: ScrNoteOperations.GetText wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1669_"


class TestIssue1669ScrNoteGetTextWsHandle:
    @pytest.mark.live_phase("ScrNoteOperations", "write")
    def test_gettext_respects_explicit_writing_system(self, target_sandbox):
        books = list(target_sandbox.ScrBooks.GetAll())
        if not books:
            pytest.skip("Target has no ScrBooks for scripture note test")
        book = books[0]
        sections = list(target_sandbox.ScrSections.GetAll(book))
        if not sections:
            pytest.skip("Book has no sections for paragraph anchor")
        section = sections[0]
        paras = list(target_sandbox.ScrTxtParas.GetAll(section))
        if not paras:
            pytest.skip("Section has no paragraphs for note Create")

        para = paras[0]
        ws_anal = target_sandbox.project.DefaultAnalWs
        marker = f"{TEST_PREFIX}note_ws_gate"
        other_ws = ws_anal
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_anal:
                other_ws = ws_def.Handle
                break

        note = None
        try:
            note = target_sandbox.ScrNotes.Create(book, para, marker, "translator_note")
            target_sandbox.ScrNotes.SetText(note, marker, ws_anal)
            assert target_sandbox.ScrNotes.GetText(note, ws_anal) == marker
            if other_ws != ws_anal:
                assert target_sandbox.ScrNotes.GetText(note, other_ws) == ""
        finally:
            if note is not None:
                target_sandbox.ScrNotes.Delete(note)