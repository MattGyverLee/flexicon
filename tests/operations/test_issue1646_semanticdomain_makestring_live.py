#
#   test_issue1646_semanticdomain_makestring_live.py
#
#   Live round-trip for issue #1646: SetDescription / SetAbbreviation
#   with MakeString on a target sandbox domain.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


class TestIssue1646SemanticDomainMakeStringLive:
    def test_setdescription_and_setabbreviation_round_trip(self, target_sandbox):
        project = target_sandbox
        ops = project.SemanticDomains
        assert project.writeEnabled

        created = ops.Create("TEST_1646_mkstr", "TEST.1646")
        try:
            ops.SetDescription(created, "TEST description 1646")
            assert "TEST description 1646" in ops.GetDescription(created)

            ops.SetAbbreviation(created, "TEST.1646a")
            assert ops.GetAbbreviation(created) == "TEST.1646a"
        finally:
            if created is not None:
                ops.Delete(created)