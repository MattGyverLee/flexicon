#
#   test_issue1675_scrsection_getheading_wshandle_live.py
#
#   Live verification for issue #1675: ScrSectionOperations.GetHeading wsHandle.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1675_"


class TestIssue1675ScrSectionGetHeadingWsHandle:
    @pytest.mark.live_phase("ScrSectionOperations", "write")
    def test_getheading_respects_explicit_writing_system(self, target_sandbox):
        books = list(target_sandbox.ScrBooks.GetAll())
        if not books:
            pytest.skip("Target has no Scripture books for section heading test")
        book = books[0]
        heading_seed = f"{TEST_PREFIX}heading"
        section = target_sandbox.ScrSections.Create(book, heading_seed, "")
        assert section is not None

        ws_vern = target_sandbox.project.DefaultVernWs
        marker = f"{TEST_PREFIX}sect_ws_gate"
        other_ws = ws_vern
        for ws_def in target_sandbox.WritingSystems.GetAll():
            if ws_def.Handle != ws_vern:
                other_ws = ws_def.Handle
                break

        original = target_sandbox.ScrSections.GetHeading(section, ws_vern)
        try:
            target_sandbox.ScrSections.SetHeading(section, marker, ws_vern)
            assert target_sandbox.ScrSections.GetHeading(section, ws_vern) == marker
            if other_ws != ws_vern:
                assert target_sandbox.ScrSections.GetHeading(section, other_ws) == ""
        finally:
            target_sandbox.ScrSections.SetHeading(section, original, ws_vern)
            target_sandbox.ScrSections.Delete(section)