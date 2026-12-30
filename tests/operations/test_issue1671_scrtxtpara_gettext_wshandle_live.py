#
#   test_issue1671_scrtxtpara_gettext_wshandle_live.py
#
#   Live verification for issue #1671: ScrTxtParaOperations.GetText wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1671_"


class TestIssue1671ScrTxtParaGetTextWsHandle:
    @pytest.mark.live_phase("ScrTxtParaOperations", "write")
    def test_gettext_respects_explicit_writing_system(self, target_sandbox):
        books = list(target_sandbox.ScrBooks.GetAll())
        if not books:
            pytest.skip("Target has no ScrBooks for scripture paragraph test")
        book = books[0]
        sections = list(target_sandbox.ScrSections.GetAll(book))
        if not sections:
            pytest.skip("Book has no sections")
        section = sections[0]
        paras = list(target_sandbox.ScrTxtParas.GetAll(section))
        if not paras:
            pytest.skip("Section has no paragraphs")

        para = paras[0]
        ws_vern = target_sandbox.project.DefaultVernWs
        marker = f"{TEST_PREFIX}para_ws_gate"
        other_ws = ws_vern
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_vern:
                other_ws = ws_def.Handle
                break

        original = target_sandbox.ScrTxtParas.GetText(para, ws_vern)
        try:
            target_sandbox.ScrTxtParas.SetText(para, marker, ws_vern)
            assert target_sandbox.ScrTxtParas.GetText(para, ws_vern) == marker
            if other_ws != ws_vern:
                assert target_sandbox.ScrTxtParas.GetText(para, other_ws) == ""
        finally:
            target_sandbox.ScrTxtParas.SetText(para, original, ws_vern)