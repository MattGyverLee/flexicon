#
#   test_issue1373_virtual_ordering_live.py
#
#   Live read smoke for VirtualOrderingOperations (issue #1373).
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_virtual_ordering_get_all_round_trip(sena3_sandbox):
    """Enumerate virtual orderings and read descriptors without raising."""
    project = sena3_sandbox
    count = 0
    for vo in project.VirtualOrdering.GetAll():
        count += 1
        desc = project.VirtualOrdering.GetDescriptor(vo)
        assert "field" in desc
        assert "member_guids" in desc
        assert isinstance(desc["member_guids"], list)
        if desc["source_guid"]:
            matches = project.VirtualOrdering.GetBySource(vo.SourceRA)
            assert any(m.Guid == vo.Guid for m in matches)
    # Sena 3 may have zero or more; the call must succeed either way.
    assert count >= 0