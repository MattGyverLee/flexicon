#
#   test_issue1673_paragraph_gettext_wshandle_live.py
#
#   Live verification for issue #1673: ParagraphOperations.GetText wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1673_"


class TestIssue1673ParagraphGetTextWsHandle:
    @pytest.mark.live_phase("ParagraphOperations", "write")
    def test_gettext_respects_explicit_writing_system(self, target_sandbox):
        name = f"{TEST_PREFIX}text"
        text = target_sandbox.Texts.Create(name)
        para = target_sandbox.Paragraphs.Create(text, f"{TEST_PREFIX}seed.")
        assert para is not None

        ws_vern = target_sandbox.project.DefaultVernWs
        marker = f"{TEST_PREFIX}para_ws_gate"
        other_ws = ws_vern
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_vern:
                other_ws = ws_def.Handle
                break

        original = target_sandbox.Paragraphs.GetText(para, ws_vern)
        try:
            target_sandbox.Paragraphs.SetText(para, marker, ws_vern)
            assert target_sandbox.Paragraphs.GetText(para, ws_vern) == marker
            if other_ws != ws_vern:
                assert target_sandbox.Paragraphs.GetText(para, other_ws) == ""
        finally:
            target_sandbox.Paragraphs.SetText(para, original, ws_vern)
            target_sandbox.Paragraphs.Delete(para)
            target_sandbox.Texts.Delete(text)