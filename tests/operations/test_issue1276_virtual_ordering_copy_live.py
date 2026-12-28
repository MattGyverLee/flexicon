#
#   test_issue1276_virtual_ordering_copy_live.py
#
#   Live round-trip for the VirtualOrdering copy surface (issue #1276):
#   CreateOrUpdate reproduces a custom sequence, GetAll filters find it,
#   and the sync bag round-trips -- all read back from the LCM, not from
#   the values passed in.
#
#   Run on a FieldWorks host:
#     FLEXLIBS_REQUIRE_LIVE=1 python -m pytest \
#       tests/operations/test_issue1276_virtual_ordering_copy_live.py \
#       -m requires_live_project -q
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_create_or_update_reproduces_ordering(target_sandbox):
    project = target_sandbox
    owner = project.LexEntry.Create("TEST_vo_owner")
    member_a = project.LexEntry.Create("TEST_vo_member_a")
    member_b = project.LexEntry.Create("TEST_vo_member_b")
    member_guids = [str(member_b.Guid), str(member_a.Guid)]

    vo = project.VirtualOrdering.CreateOrUpdate(
        owner, "Subentries", member_guids
    )

    # Read back through the enumeration surface, not the returned object.
    found = list(
        project.VirtualOrdering.GetAll(source=owner, field="Subentries")
    )
    assert len(found) == 1
    desc = project.VirtualOrdering.GetDescriptor(found[0])
    assert desc["source_guid"] == str(owner.Guid)
    assert desc["field"] == "Subentries"
    assert desc["member_guids"] == member_guids
    assert str(vo.Guid) == desc["guid"]

    # Second call updates in place instead of raising on the duplicate.
    reversed_guids = list(reversed(member_guids))
    updated = project.VirtualOrdering.CreateOrUpdate(
        owner, "Subentries", reversed_guids
    )
    assert str(updated.Guid) == desc["guid"]
    props = project.VirtualOrdering.GetSyncableProperties(updated)
    assert props["SourceGuid"] == str(owner.Guid)
    assert props["MemberGuids"] == reversed_guids

    # Applying the bag back is a no-op with nothing skipped.
    assert project.VirtualOrdering.ApplySyncableProperties(updated, props) == []
