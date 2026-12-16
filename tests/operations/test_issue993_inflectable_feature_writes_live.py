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
def test_issue993_add_to_pos_and_makefeatstruc_on_stem(target_sandbox):
    """AddInflectableFeature on POS; MakeFeatStruc attaches to stem MSA."""
    from SIL.LCModel import IMoStemMsa

    project = target_sandbox
    infl_ops = project.InflectionFeatures
    pos_list = list(project.POS.GetAll())
    assert pos_list, "Target sandbox needs at least one POS"
    pos = pos_list[0]

    feat = infl_ops.Create(f"{TEST_PREFIX}tense", "tns", type="closed")
    entry = project.LexEntry.Create(f"{TEST_PREFIX}entry")
    try:
        val = infl_ops.CreateValue(feat, f"{TEST_PREFIX}pres", "prs")
        infl_ops.AddInflectableFeature(pos, feat)
        attached = {int(f.Hvo) for f in infl_ops.GetInflectableFeatures(pos)}
        assert int(feat.Hvo) in attached

        sense = entry.SensesOS[0]
        stem = project.MSA.CreateStem(sense, pos)
        stem_hvo = stem.Hvo
        specs = {int(feat.Hvo): int(val.Hvo)}
        infl_ops.MakeFeatStruc(specs, owner=project.Object(stem_hvo))

        fresh = IMoStemMsa(project.Object(stem_hvo))
        assert fresh.MsFeaturesOA is not None
        spec_guids = {str(s.FeatureRA.Guid) for s in fresh.MsFeaturesOA.FeatureSpecsOC}
        assert str(feat.Guid) in spec_guids
    finally:
        try:
            infl_ops.RemoveInflectableFeature(pos, feat)
        except Exception:
            pass
        infl_ops.FeatureDelete(feat)
        project.LexEntry.Delete(entry)


@pytest.mark.live_phase("InflectionFeatureOperations", "modify")
def test_issue993_type_add_feature_on_struct_type(target_sandbox):
    """TypeAddFeature appends to IFsFeatStrucType.FeaturesRS with LCM readback."""
    project = target_sandbox
    infl_ops = project.InflectionFeatures
    child = infl_ops.Create(f"{TEST_PREFIX}num", "num", type="closed")
    ftype = infl_ops.TypeCreate(f"{TEST_PREFIX}agrType", "agr")
    try:
        pre = {int(f.Hvo) for f in infl_ops.TypeGetFeatures(ftype)}
        infl_ops.TypeAddFeature(ftype, child)
        post = {int(f.Hvo) for f in infl_ops.TypeGetFeatures(ftype)}
        print(f"\n#993 TypeAddFeature pre={pre} post={post}")
        assert int(child.Hvo) in post
        assert post - pre == {int(child.Hvo)}
    finally:
        infl_ops.FeatureDelete(child)