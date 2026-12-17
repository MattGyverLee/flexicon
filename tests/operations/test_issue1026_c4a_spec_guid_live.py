#
#   test_issue1026_c4a_spec_guid_live.py
#
#   Live check: C4a legacy list preserves closed-spec row GUID (#1026).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import sys
import uuid

import pytest


def _require_lcmodel():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


@pytest.fixture
def msa_owner(target_sandbox):
    _require_lcmodel()
    from SIL.LCModel import ILexSenseFactory

    sandbox = target_sandbox
    entry = sandbox.LexEntry.Create(lexeme_form="TEST_1026")
    senses = list(entry.SensesOS)
    if not senses:
        factory = sandbox.project.ServiceLocator.GetService(ILexSenseFactory)
        new_sense = factory.Create()
        entry.SensesOS.Add(new_sense)
        senses = [new_sense]
    pos_obj = sandbox.POS.Create("TEST_1026_pos", "t26p")
    stem = sandbox.MSA.CreateStem(senses[0], pos_obj)

    yield sandbox, stem, entry, pos_obj

    try:
        sandbox.LexEntry.Delete(entry)
    except Exception:
        pass
    try:
        sandbox.POS.Delete(pos_obj)
    except Exception:
        pass


@pytest.mark.requires_live_project
class TestIssue1026C4aSpecGuidLive:
    @pytest.mark.live_phase("BaseOperations", "modify")
    def test_legacy_list_honors_spec_guid(self, msa_owner):
        sandbox, stem, entry, pos_obj = msa_owner
        infl_ops = sandbox.InflectionFeatures

        feat = infl_ops.Create("TEST_1026_feat", "t26f", type="closed")
        value = infl_ops.CreateValue(feat, "TEST_1026_val", "t26v")
        spec_guid = str(uuid.uuid4())

        concrete_owner, prop_name = sandbox.MSA._ResolveFeatureStrucOwner(stem)
        sandbox.MSA._ApplyFeatureStruc(
            concrete_owner,
            prop_name,
            [
                {
                    "FeatureGuid": str(feat.Guid),
                    "ValueGuid": str(value.Guid),
                    "SpecGuid": spec_guid,
                },
            ],
            on_unresolved="raise",
            label="TEST #1026",
        )

        reread_bare = sandbox.Object(stem.Hvo)
        reread_owner, reread_prop = sandbox.MSA._ResolveFeatureStrucOwner(
            reread_bare
        )
        reread_struct = getattr(reread_owner, reread_prop)
        assert reread_struct.FeatureSpecsOC.Count == 1
        cv = sandbox.MSA._CastFsClosedValue(reread_struct.FeatureSpecsOC[0])
        assert str(cv.Guid).lower() == spec_guid.lower()