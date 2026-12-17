#
#   test_issue998_feature_spec_guid_live.py
#
#   Live verification for issue #998: feature-spec row GUID preservation.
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
    entry = sandbox.LexEntry.Create(lexeme_form="TEST_issue998")
    senses = list(entry.SensesOS)
    if not senses:
        factory = sandbox.project.ServiceLocator.GetService(ILexSenseFactory)
        new_sense = factory.Create()
        entry.SensesOS.Add(new_sense)
        senses = [new_sense]
    pos_obj = sandbox.POS.Create("TEST_issue998_pos", "t98p")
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
class TestIssue998FeatureSpecGuidLive:
    @pytest.mark.live_phase("BaseOperations", "modify")
    def test_closed_spec_guid_roundtrips_through_c4_apply(self, msa_owner):
        sandbox, stem, entry, pos_obj = msa_owner
        infl_ops = sandbox.InflectionFeatures

        feat = infl_ops.Create("TEST_998_feat", "t98f", type="closed")
        value = infl_ops.CreateValue(feat, "TEST_998_val", "t98v")
        closed_spec_guid = str(uuid.uuid4())

        concrete_owner, prop_name = sandbox.MSA._ResolveFeatureStrucOwner(stem)
        spec_dict = {
            "TypeGuid": None,
            "specs": {
                str(feat.Guid): {
                    "ValueGuid": str(value.Guid),
                    "SpecGuid": closed_spec_guid,
                },
            },
        }

        sandbox.MSA._ApplyFeatureStruc(
            concrete_owner, prop_name, spec_dict, on_unresolved="raise",
            label="TEST #998",
        )

        reread_bare = sandbox.Object(stem.Hvo)
        reread_owner, reread_prop = sandbox.MSA._ResolveFeatureStrucOwner(
            reread_bare
        )
        reread_struct = getattr(reread_owner, reread_prop)
        c4 = sandbox.MSA._GetFeatureStruc(reread_struct)

        entry = c4["specs"][str(feat.Guid)]
        assert entry["ValueGuid"] == str(value.Guid)
        assert entry["SpecGuid"].lower() == closed_spec_guid.lower()

        from SIL.LCModel import IFsClosedValue

        for raw in reread_struct.FeatureSpecsOC:
            if raw.ClassName != "FsClosedValue":
                continue
            cv = IFsClosedValue(raw)
            if cv.FeatureRA and str(cv.FeatureRA.Guid) == str(feat.Guid):
                assert str(cv.Guid).lower() == closed_spec_guid.lower()
                break
        else:
            pytest.fail("Closed value spec not found after apply")