#
#   test_issue1663_scrannotations_book_annotations_offline.py
#
#   Offline ratchet for issue #1663: ScrAnnotationsOperations must use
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
    / "ScrAnnotationsOperations.py"
)


def test_scrannotations_create_uses_book_annotations_os_not_footnotes_os():
    text = PY.read_text(encoding="utf-8")
    create_start = text.index("def Create(")
    create_end = text.index("\n    @OperationsMethod", create_start + 1)
    block = text[create_start:create_end]
    assert "FootnotesOS" not in block
    assert "BookAnnotationsOS" in block
    assert "CanonicalNum" in block


def test_scrannotations_getforbook_uses_get_book_annotations_helper():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetForBook(")
    end = text.index("\n    # ---", start)
    block = text[start:end]
    assert "FootnotesOS" not in block
    assert "__GetBookAnnotations" in block


def test_scrannotations_helpers_target_scripture_book_annotations_os():
    text = PY.read_text(encoding="utf-8")
    helper_start = text.index("def __GetScripture(")
    helper_end = text.index("\n    def __GetBookAnnotations", helper_start)
    block = text[helper_start:helper_end]
    assert "TranslatedScriptureOA" in block
    helper_start = text.index("def __GetBookAnnotations(")
    block = text[helper_start : helper_start + 600]
    assert "BookAnnotationsOS" in block
    assert "CanonicalNum" in block