#
#   test_issue1642_semanticdomain_setnumber_live.py
#
#   Live gate for issue #1642 SetNumber on SemanticDomainOperations.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1642_"


@pytest.mark.requires_live_project
class TestIssue1642SemanticDomainSetNumberLive:
    """SetNumber must persist and read back from the LCM."""

    @pytest.mark.live_phase("SemanticDomainOperations", "write")
    def test_set_number_read_back(self, target_sandbox):
        sd = target_sandbox.SemanticDomains
        parent = None
        child = None
        try:
            parent = sd.Create(f"{TEST_PREFIX}parent", "900.1642")
            child = sd.Duplicate(parent)
            sd.SetNumber(child, "900.1642.1")
            assert sd.GetNumber(child) == "900.1642.1"

            reloaded = sd.Find("900.1642.1")
            assert reloaded is not None
            assert int(reloaded.Hvo) == int(child.Hvo)
        finally:
            for obj in (child, parent):
                if obj is not None:
                    try:
                        sd.Delete(obj)
                    except Exception:
                        pass