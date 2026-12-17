#
#   test_issue997_ws_store_live.py
#
#   Live verification for issue #997 on target_sandbox: stored-but-inactive
#   writing systems are visible to ExistsInStore / GetAllInStore and sync
#   export when include_stored_inactive=True.
#
#   Invocation:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue997_ws_store_live.py \
#         -m requires_live_project -q
#
#   Platform: Python.NET / FieldWorks 9+
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_997_"
FR_TAG = "fr"
FR_NAME_TEXT = f"{TEST_PREFIX}nom_francais"
EN_NAME_TEXT = f"{TEST_PREFIX}english_name"


def _make_store_present_inactive_fr(project):
    """Return fr handle after ensuring fr is in the store but not active."""
    ws_ops = project.WritingSystems
    if not ws_ops.ExistsInStore(FR_TAG):
        ws = ws_ops.Create(FR_TAG, "French", is_vernacular=False)
    else:
        ws = ws_ops._GetWSByTag(FR_TAG)
    lp = project.lp
    current = lp.CurrentAnalysisWritingSystems
    if current.Contains(ws):
        current.Remove(ws)
    assert ws_ops.ExistsInStore(FR_TAG) is True, (
        "Precondition: fr must exist in the LDML store."
    )
    assert ws_ops.Exists(FR_TAG) is False, (
        "Precondition: fr must be inactive (not in active union)."
    )
    return ws.Handle


class TestIssue997WsStoreLive:
    @pytest.mark.live_phase("WritingSystemOperations", "read")
    def test_store_inactive_fr_sync_export(self, target_sandbox):
        from SIL.LCModel.Core.Text import TsStringUtils

        project = target_sandbox
        fr_handle = _make_store_present_inactive_fr(project)

        en_ws = next(ws for ws in project.WritingSystems.GetAll() if ws.Id == "en")
        sd = project.SemanticDomains.Create(
            f"{TEST_PREFIX}Domain",
            "997.1",
        )
        sd.Name.set_String(
            en_ws.Handle,
            TsStringUtils.MakeString(EN_NAME_TEXT, en_ws.Handle),
        )
        sd.Name.set_String(
            fr_handle,
            TsStringUtils.MakeString(FR_NAME_TEXT, fr_handle),
        )

        reread = cast_to_concrete(project.project.ServiceLocator.GetObject(sd.Hvo))
        assert project.WritingSystems.ExistsInStore(FR_TAG) is True
        active_ids = {ws.Id for ws in project.WritingSystems.GetAll()}
        assert FR_TAG not in active_ids

        default_props = project.SemanticDomains.GetSyncableProperties(reread)
        assert FR_TAG not in default_props.get("Name", {}), (
            "Default GetSyncableProperties must stay active-only."
        )
        assert default_props["Name"].get("en") == EN_NAME_TEXT

        full_props = project.SemanticDomains.GetSyncableProperties(
            reread, include_stored_inactive=True
        )
        assert full_props["Name"].get(FR_TAG) == FR_NAME_TEXT, (
            "Opt-in export must surface text in stored-but-inactive fr."
        )
        assert full_props["Name"].get("en") == EN_NAME_TEXT