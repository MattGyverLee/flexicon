#
#   test_issue1693_scrnote_type_live.py
#
#   Live verification for issue #1693 ScrNote type round-trip.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import pytest

from SIL.LCModel.Core.KernelInterfaces import ITsString

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1693_"


def _first_book_section_para(sandbox):
    for book in sandbox.ScrBooks.GetAll():
        for section in sandbox.ScrSections.GetAll(book):
            paras = list(sandbox.ScrTxtParas.GetAll(section))
            if paras:
                return book, section, paras[0]
    return None, None, None


def _translator_type_token(sandbox):
    """Pick a Create type token that resolves on this project."""
    lp = sandbox.project.project.LangProject
    anno_list = lp.AnnotationDefsOA
    if not anno_list:
        return None
    ws = sandbox.project.project.DefaultAnalWs
    for defn in anno_list.PossibilitiesOS:
        name = ITsString(defn.Name.get_String(ws)).Text
        if "translator" in name.lower():
            slug = name.lower().replace(" ", "_")
            slug = "".join(c for c in slug if c.isalnum() or c == "_")
            return slug or None
    return None


@pytest.mark.requires_live_project
class TestIssue1693ScrNoteTypeRoundTrip:
    def test_create_gettype_round_trip(self, target_sandbox):
        sandbox = target_sandbox
        if not sandbox.writeEnabled:
            pytest.skip("sandbox is read-only")

        type_token = _translator_type_token(sandbox)
        if type_token is None:
            pytest.skip("no translator-like annotation definition in project")

        book, _section, para = _first_book_section_para(sandbox)
        if para is None:
            pytest.skip("target sandbox has no Scripture paragraph")

        note = None
        try:
            note = sandbox.ScrNotes.Create(
                book,
                para,
                f"{TEST_PREFIX}type gate",
                type_token,
            )
            assert sandbox.ScrNotes.GetType(note) == type_token
        finally:
            if note is not None:
                sandbox.ScrNotes.Delete(note)