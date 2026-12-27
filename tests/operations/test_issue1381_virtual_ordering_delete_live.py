#
#   test_issue1381_virtual_ordering_delete_live.py
#
#   Live write smoke for VirtualOrderingOperations.Delete (issue #1381).
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


@pytest.mark.skip(reason="Live delete needs FieldWorks + scratch entry; run on Windows target_sandbox")
def test_delete_virtual_ordering_round_trip(target_sandbox):
    """Placeholder gate: enable when live VM with FLEx is available."""
    project = target_sandbox
    assert project.VirtualOrdering is not None