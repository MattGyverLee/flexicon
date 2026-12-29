#
#   test_issue1636_semanticdomain_setabbreviation_live.py
#
#   Live gate for issue #1636 SetAbbreviation on SemanticDomainOperations.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1636_"


@pytest.mark.requires_live_project
class TestIssue1636SemanticDomainSetAbbreviationLive:
    """SetAbbreviation must persist and read back from the LCM."""

    @pytest.mark.live_phase("SemanticDomainOperations", "write")
    def test_set_abbreviation_read_back(self, target_sandbox):
        sd_ops = target_sandbox.SemanticDomains
        name = f"{TEST_PREFIX}domain"
        number = "9636.1"
        updated_number = "9636.2"

        domain = None
        try:
            domain = sd_ops.Create(name, number)
            assert sd_ops.GetAbbreviation(domain) == number

            sd_ops.SetAbbreviation(domain, updated_number)
            assert sd_ops.GetAbbreviation(domain) == updated_number
            assert sd_ops.GetNumber(domain) == updated_number

            reloaded_hvo = int(domain.Hvo)
            sd_ops.Delete(domain)
            domain = None

            for remaining in sd_ops.GetAll():
                assert int(remaining.Hvo) != reloaded_hvo
        finally:
            if domain is not None:
                try:
                    sd_ops.Delete(domain)
                except Exception:
                    pass