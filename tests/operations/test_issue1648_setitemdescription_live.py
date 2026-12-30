#
#   test_issue1648_setitemdescription_live.py
#
#   Live gate for issue #1648 SetItemDescription MakeString write path.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1648_"


@pytest.mark.requires_live_project
class TestIssue1648SetItemDescriptionLive:
    @pytest.mark.live_phase("PossibilityListOperations", "write")
    def test_set_item_description_round_trips(self, target_sandbox):
        sandbox = target_sandbox
        pl = sandbox.PossibilityLists
        pos_list = pl.FindList("Parts of Speech")
        assert pos_list is not None

        item = pl.CreateItem(pos_list, f"{TEST_PREFIX}POS", "en")
        desc = f"{TEST_PREFIX}description text"
        try:
            pl.SetItemDescription(item, desc, "en")
            read_back = pl.GetItemDescription(item, "en")
            assert read_back == desc
        finally:
            pl.DeleteItem(item)