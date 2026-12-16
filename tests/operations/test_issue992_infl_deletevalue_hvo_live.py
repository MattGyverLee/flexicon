#
#   test_issue992_infl_deletevalue_hvo_live.py
#
#   Live verification for issue #992 InflectionFeatureOperations.DeleteValue.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_992_"


@pytest.mark.live_phase("InflectionFeatureOperations", "modify")
def test_issue992_delete_value_removes_unreferenced_value(target_sandbox):
    """DeleteValue removes an unreferenced inflection symbolic value."""
    project = target_sandbox
    infl_ops = project.InflectionFeatures
    feat = infl_ops.Create(f"{TEST_PREFIX}feat", "F", type="closed")
    try:
        keep = infl_ops.CreateValue(feat, f"{TEST_PREFIX}keep", "k")
        drop = infl_ops.CreateValue(feat, f"{TEST_PREFIX}drop", "d")
        infl_ops.DeleteValue(drop)
        remaining = {int(v.Hvo) for v in infl_ops.FeatureGetValues(feat)}
        assert int(keep.Hvo) in remaining
        assert int(drop.Hvo) not in remaining
    finally:
        infl_ops.FeatureDelete(feat)