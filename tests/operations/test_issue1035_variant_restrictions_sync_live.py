#
#   test_issue1035_variant_restrictions_sync_live.py
#
#   Issue #1035: VariantOperations sync must round-trip owning-entry Restrictions.
#   Verified on target_sandbox (tempdir copy only).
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
class TestIssue1035Live:

    def test_variant_ref_restrictions_roundtrip(self, target_sandbox):
        from SIL.LCModel.Core.KernelInterfaces import ITsString

        p = target_sandbox
        ws_id, handle = _vernacular(p)
        vtype = next(iter(p.Variants.GetAllTypes()), None)
        if vtype is None:
            pytest.skip("Target has no variant types")

        e1 = p.LexEntry.Create(f"{TEST_PREFIX}e1035a")
        p.LexEntry.SetRestrictions(e1, f"{TEST_PREFIX}restA")
        ref1 = p.Variants.Create(e1, f"{TEST_PREFIX}formA", vtype)
        e2 = p.LexEntry.Create(f"{TEST_PREFIX}e1035b")
        ref2 = p.Variants.Create(e2, f"{TEST_PREFIX}placeholder", vtype)

        props = p.Variants.GetSyncableProperties(ref1)
        assert (
            props.get("Restrictions", {}).get(ws_id) == f"{TEST_PREFIX}restA"
        ), props

        mapped = dict(props)
        mapped["Restrictions"] = {SRC_WS: props["Restrictions"][ws_id]}
        p.Variants.ApplySyncableProperties(
            ref2, mapped, ws_map={SRC_WS: ws_id}
        )
        got = ITsString(e2.Restrictions.get_String(handle)).Text
        assert got == f"{TEST_PREFIX}restA", got