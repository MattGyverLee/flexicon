#
#   test_issue1661_scrnote_book_annotations_offline.py
#
#   Offline ratchet for issue #1661: ScrNoteOperations must use
#   Scripture.BookAnnotationsOS (per-book IScrBookAnnotations), not
#   book.FootnotesOS (IScrFootnote sequence).
#
#   Copyright 2026
#

from pathlib import Path

PY = (
    Path(__file__).resolve().parents[2]
    / "flexicon"
    / "code"
    / "Scripture"
    / "ScrNoteOperations.py"
)


def test_scrnote_create_uses_book_annotations_os_not_footnotes_os():
    text = PY.read_text(encoding="utf-8")
    create_start = text.index("def Create(")
    create_end = text.index("\n    @OperationsMethod", create_start + 1)
    block = text[create_start:create_end]
    assert "FootnotesOS" not in block
    assert "__GetOrCreateBookAnnotations" in block


def test_scrnote_find_getall_use_get_book_annotations_helper():
    text = PY.read_text(encoding="utf-8")
    for anchor in ("def Find(", "def GetAll("):
        start = text.index(anchor)
        end = text.index("\n    @OperationsMethod", start + 1)
        block = text[start:end]
        assert "FootnotesOS" not in block
        assert "__GetBookAnnotations" in block


def test_scrnote_helpers_target_scripture_book_annotations_os():
    text = PY.read_text(encoding="utf-8")
    helper_start = text.index("def __GetScripture(")
    helper_end = text.index("def __WSHandle(", helper_start)
    block = text[helper_start:helper_end]
    assert "TranslatedScriptureOA" in block
    assert "BookAnnotationsOS" in block
    assert "CanonicalNum" in block