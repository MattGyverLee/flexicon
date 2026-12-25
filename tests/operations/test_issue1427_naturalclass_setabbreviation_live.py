#
#   test_issue1427_naturalclass_setabbreviation_live.py
#
#   Live gate for issue #1427 SetAbbreviation on NaturalClassOperations.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1427_"


@pytest.mark.requires_live_project
class TestIssue1427NaturalClassSetAbbreviationLive:
    """SetAbbreviation must persist and read back from the LCM."""

    @pytest.mark.live_phase("NaturalClassOperations", "write")
    def test_set_abbreviation_read_back(self, target_sandbox):
        nc_ops = target_sandbox.NaturalClasses
        name = f"{TEST_PREFIX}nc"
        initial_abbr = "I42"
        updated_abbr = "U42"

        nc = None
        try:
            nc = nc_ops.Create(name, initial_abbr)
            assert nc_ops.GetAbbreviation(nc) == initial_abbr

            nc_ops.SetAbbreviation(nc, updated_abbr)
            assert nc_ops.GetAbbreviation(nc) == updated_abbr

            reloaded_hvo = int(nc.Hvo)
            nc_ops.Delete(nc)
            nc = None

            for remaining in nc_ops.GetAll():
                assert int(remaining.Hvo) != reloaded_hvo
        finally:
            if nc is not None:
                try:
                    nc_ops.Delete(nc)
                except Exception:
                    pass