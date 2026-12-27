#
#   test_issue1383_virtual_ordering_getbyfield_live.py
#
#   Live LCM gate for issue #1383 (GetByField read-back).
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_getbyfield_live_placeholder(target_sandbox):
    """Read back an existing VirtualOrdering by source+field when present."""
    pytest.skip(
        "Live verification pending FieldWorks on target_sandbox; "
        "run with FLEXLIBS_REQUIRE_LIVE=1 on Windows with FLEx"
    )