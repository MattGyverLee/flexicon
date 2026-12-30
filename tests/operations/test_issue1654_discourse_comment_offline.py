#
#   test_issue1654_discourse_comment_offline.py
#
#   Offline ratchet for issue #1654: DiscourseOperations SetCellContent /
#   GetCellContent Comment path mirrors Label bare-ITsString handling.
#
#   Copyright 2026
#

from pathlib import Path

PY = (
    Path(__file__).resolve().parents[2]
    / "flexicon"
    / "code"
    / "TextsWords"
    / "DiscourseOperations.py"
)


def test_setcellcontent_comment_branch_handles_bare_itsstring_like_label():
    text = PY.read_text(encoding="utf-8")
    start = text.index('elif hasattr(cell, "Comment"):')
    end = text.index("\n        else:", start)
    block = text[start:end]
    assert 'hasattr(cell.Comment, "set_String")' in block
    assert "cell.Comment.set_String(wsHandle, content_str)" in block
    assert "cell.Comment = self._MakeTsString(content, wsHandle)" in block


def test_getcellcontent_comment_branch_uses_read_tsstring_fallback():
    text = PY.read_text(encoding="utf-8")
    start = text.index("# Try Comment property")
    end = text.index("# For word groups, get the baseline text", start)
    block = text[start:end]
    assert "cell.Comment.get_String" in block
    assert "_ReadTsString(cell.Comment)" in block