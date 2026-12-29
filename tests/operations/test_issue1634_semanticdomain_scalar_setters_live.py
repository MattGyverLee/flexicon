#
#   test_issue1634_semanticdomain_scalar_setters_live.py
#
#   Live gate for issue #1634 scalar code setters on SemanticDomainOperations.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1634_"


class TestIssue1634SemanticDomainScalarSettersLive:
    """SetOcmCodes / SetLouwNidaCodes must persist and read back from the LCM."""

    @pytest.mark.live_phase("SemanticDomainOperations", "write")
    def test_set_ocm_and_louwnida_codes_round_trip(self, target_sandbox):
        sd_ops = target_sandbox.SemanticDomains
        domain = sd_ops.Create(f"{TEST_PREFIX}codes", "999.1634")
        try:
            sd_ops.SetOcmCodes(domain, "484")
            sd_ops.SetLouwNidaCodes(domain, "31.35")

            reloaded = target_sandbox.Object(domain.Guid)
            assert sd_ops.GetOcmCodes(reloaded) == "484"
            assert sd_ops.GetLouwNidaCodes(reloaded) == "31.35"

            sd_ops.SetOcmCodes(reloaded, "")
            sd_ops.SetLouwNidaCodes(reloaded, "")
            cleared = target_sandbox.Object(domain.Guid)
            assert sd_ops.GetOcmCodes(cleared) == ""
            assert sd_ops.GetLouwNidaCodes(cleared) == ""
        finally:
            sd_ops.Delete(domain)