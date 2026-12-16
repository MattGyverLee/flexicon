#
#   test_issue997_ws_store_live.py
#
#   Live verification for issue #997 on target_sandbox.
#
#   Invocation:
#     FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest \
#         tests/operations/test_issue997_ws_store_live.py \
#         -m requires_live_project -q
#
#   Platform: Python.NET / FieldWorks 9+
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _store_tags(project):
    mgr = project.project.ServiceLocator.WritingSystemManager
    return {ws.Id for ws in mgr.WritingSystems}


def _active_tags(project):
    return {ws.Id for ws in project.WritingSystems.GetAll()}


class TestIssue997WsStoreLive:
    @pytest.mark.live_phase("WritingSystemOperations", "read")
    def test_store_superset_of_active_when_inactive_present(self, target_sandbox):
        project = target_sandbox
        store = _store_tags(project)
        active = _active_tags(project)
        assert active <= store
        for tag in store - active:
            assert project.WritingSystems.Exists(tag) is False
            assert project.WritingSystems.ExistsInStore(tag) is True