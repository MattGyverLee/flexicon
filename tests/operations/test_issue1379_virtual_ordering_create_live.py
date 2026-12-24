#
#   test_issue1379_virtual_ordering_create_live.py
#
#   Live write smoke for VirtualOrderingOperations.Create (issue #1379).
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


@pytest.mark.skip(reason="Live create needs FieldWorks + scratch entry; run on Windows target_sandbox")
def test_create_virtual_ordering_round_trip(target_sandbox):
    """Placeholder gate: enable when live VM with FLEx is available."""
    project = target_sandbox
    assert project.VirtualOrdering is not None