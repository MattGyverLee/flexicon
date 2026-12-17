#
#   test_issue1029_variant_comment_bibliography_sync_live.py
#
#   Issue #1029: VariantOperations sync must round-trip owning-entry
#   Comment and Bibliography. Verified on target_sandbox (tempdir copy only).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

TEST_PREFIX = "TEST_"
SRC_WS = "zz-src"


def _vernacular(project):
    ws = project.project.VernacularWs
    for w in project.WritingSystems.GetAll():
        if w.Handle == ws:
            return w.Id, ws
    raise AssertionError("no vernacular WS")


@pytest.mark.requires_live_project
class TestIssue1029Live:

    def test_variant_ref_comment_bibliography_roundtrip(self, target_sandbox):
        from SIL.LCModel.Core.KernelInterfaces import ITsString

        p = target_sandbox
        ws_id, handle = _vernacular(p)
        vtype = next(iter(p.Variants.GetAllTypes()), None)
        if vtype is None:
            pytest.skip("Target has no variant types")

        comment_text = f"{TEST_PREFIX}comment1029"
        bib_text = f"{TEST_PREFIX}bib1029"

        e1 = p.LexEntry.Create(f"{TEST_PREFIX}e1029a")
        p.LexEntry.SetComment(e1, comment_text)
        p.LexEntry.SetBibliography(e1, bib_text)
        ref1 = p.Variants.Create(e1, f"{TEST_PREFIX}formA", vtype)
        e2 = p.LexEntry.Create(f"{TEST_PREFIX}e1029b")
        ref2 = p.Variants.Create(e2, f"{TEST_PREFIX}placeholder", vtype)

        props = p.Variants.GetSyncableProperties(ref1)
        assert props.get("Comment", {}).get(ws_id) == comment_text, props
        assert props.get("Bibliography", {}).get(ws_id) == bib_text, props

        mapped = dict(props)
        mapped["Comment"] = {SRC_WS: props["Comment"][ws_id]}
        mapped["Bibliography"] = {SRC_WS: props["Bibliography"][ws_id]}
        p.Variants.ApplySyncableProperties(
            ref2, mapped, ws_map={SRC_WS: ws_id}
        )
        got_comment = ITsString(e2.Comment.get_String(handle)).Text
        got_bib = ITsString(e2.Bibliography.get_String(handle)).Text
        assert got_comment == comment_text, got_comment
        assert got_bib == bib_text, got_bib

        p.LexEntry.Delete(e1)
        p.LexEntry.Delete(e2)