#
#   test_issue1377_virtual_ordering_sync_live.py
#
#   Live smoke for VirtualOrdering sync (issue #1377).
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_virtual_ordering_sync_round_trip_when_present(sena3_sandbox):
    """When Sena 3 has a virtual ordering, export props and apply is a no-op."""
    project = sena3_sandbox
    for vo in project.VirtualOrdering.GetAll():
        props = project.VirtualOrdering.GetSyncableProperties(vo)
        assert "Field" in props
        assert "MemberGuids" in props
        before = list(props["MemberGuids"])
        project.VirtualOrdering.ApplySyncableProperties(vo, props)
        after = project.VirtualOrdering.GetSyncableProperties(vo)["MemberGuids"]
        assert after == before
        return
    pytest.skip("No virtual orderings in Sena 3 sandbox copy")