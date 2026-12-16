#
#   test_issue993_inflectable_feature_writes_live.py
#
#   Live verification for issue #993 inflectable-feature / type writes.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_993_"


@pytest.mark.live_phase("InflectionFeatureOperations", "add")
def test_issue993_add_to_pos_and_makefeatstruc(target_sandbox):
    """AddInflectableFeature enables MakeFeatStruc for a catalog feature on Verb."""
    project = target_sandbox
    infl_ops = project.InflectionFeatures
    pos_ops = project.POS
    verb = pos_ops.Find("Verb")
    if verb is None:
        pytest.skip("Target has no Verb POS")
    feat = infl_ops.Create(f"{TEST_PREFIX}tense", "ten", type="closed")
    try:
        infl_ops.CreateValue(feat, f"{TEST_PREFIX}pres", "prs")
        infl_ops.AddInflectableFeature(verb, feat)
        attached = {int(f.Hvo) for f in infl_ops.GetInflectableFeatures(verb)}
        assert int(feat.Hvo) in attached
        fs = infl_ops.MakeFeatStruc(
            {f"{TEST_PREFIX}tense": f"{TEST_PREFIX}pres"}, owner=None
        )
        assert fs is not None
    finally:
        try:
            infl_ops.RemoveInflectableFeature(verb, feat)
        except Exception:
            pass
        infl_ops.FeatureDelete(feat)