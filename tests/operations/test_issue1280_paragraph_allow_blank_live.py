#
#   test_issue1280_paragraph_allow_blank_live.py
#
#   Live verification for issue #1280: ParagraphOperations.Create allow_blank.
#
#   Platform: Python.NET, FieldWorks 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1280_"


class TestParagraphCreateAllowBlank:
    """Create empty and whitespace-only paragraphs when opted in (#1280)."""

    @pytest.mark.live_phase("ParagraphOperations", "add")
    def test_create_blank_and_whitespace_verbatim(self, target_sandbox):
        project = target_sandbox
        texts = project.Texts
        paragraphs = project.Paragraphs

        text = texts.Create(f"{TEST_PREFIX}blank_para_text")
        try:
            empty_para = paragraphs.Create(text, "", allow_blank=True)
            ws_para = paragraphs.Create(text, "   \t  ", allow_blank=True)

            empty_read = paragraphs.GetText(empty_para)
            ws_read = paragraphs.GetText(ws_para)

            assert empty_read == "", (
                f"empty paragraph read back as {empty_read!r}, expected ''"
            )
            assert ws_read == "   \t  ", (
                f"whitespace paragraph read back as {ws_read!r}, expected verbatim"
            )
        finally:
            texts.Delete(text)