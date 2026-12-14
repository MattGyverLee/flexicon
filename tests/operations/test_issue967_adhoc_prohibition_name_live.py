#
#   test_issue967_adhoc_prohibition_name_live.py
#
#   Live gate for issue #967: MorphRuleOperations Get/SetName and
#   Get/SetDescription on ad hoc prohibitions. Morpheme and allomorph kinds
#   have no LCM Name/Description; grammatical (MoAdhocProhibGr) does.
#   Uses only target_sandbox (tempdir restore from Target .fwbackup).
#
#   Copyright 2026
#

import pytest

from flexicon.code.lcm_casting import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_967_"


def _hvos(rule_ops):
    return [int(p.Hvo) for p in rule_ops.GetAllAdhocCoProhibitions()]


@pytest.mark.requires_live_project
class TestIssue967AdhocProhibitionNameLive:
    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_morph_and_allomorph_name_description_get_empty_setters_no_op(
        self, target_sandbox
    ):
        """MoMorphAdhocProhib / MoAlloAdhocProhib: getters return '' and setters do not raise."""
        project = target_sandbox
        rule_ops = project.MorphRules

        for kind, class_name in (
            ("Morpheme", "MoMorphAdhocProhib"),
            ("Allomorph", "MoAlloAdhocProhib"),
        ):
            pre = _hvos(rule_ops)
            hvo = int(rule_ops.CreateAdhocProhibition(kind).Hvo)
            assert hvo in _hvos(rule_ops)

            bare = project.Object(hvo)
            assert bare.ClassName == class_name
            concrete = cast_to_concrete(bare)
            assert not hasattr(concrete, "Name"), f"{class_name} must not expose Name"
            assert not hasattr(concrete, "Description"), (
                f"{class_name} must not expose Description"
            )

            assert rule_ops.GetName(bare) == ""
            assert rule_ops.GetDescription(bare) == ""
            rule_ops.SetName(bare, f"{TEST_PREFIX}name")
            rule_ops.SetDescription(bare, f"{TEST_PREFIX}desc")

            fresh = project.Object(hvo)
            assert rule_ops.GetName(fresh) == ""
            assert rule_ops.GetDescription(fresh) == ""
            print(
                f"[EVIDENCE] {class_name} hvo={hvo} GetName='' GetDescription='' "
                f"after SetName/SetDescription"
            )

            rule_ops.Delete(fresh)
            post = _hvos(rule_ops)
            assert hvo not in post and post == pre

    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_grammatical_name_description_roundtrip(self, target_sandbox):
        """MoAdhocProhibGr: Get/SetName and Get/SetDescription read back from the LCM."""
        project = target_sandbox
        rule_ops = project.MorphRules
        ws = project.project.DefaultAnalWs

        pre = _hvos(rule_ops)
        created = rule_ops.CreateAdhocProhibition(
            "Grammatical",
            name=f"{TEST_PREFIX}gr",
            description=f"{TEST_PREFIX}desc",
        )
        hvo = int(created.Hvo)

        fresh = project.Object(hvo)
        assert fresh.ClassName == "MoAdhocProhibGr"
        assert rule_ops.GetName(fresh) == f"{TEST_PREFIX}gr"
        assert rule_ops.GetDescription(fresh) == f"{TEST_PREFIX}desc"

        renamed = f"{TEST_PREFIX}renamed"
        redesc = f"{TEST_PREFIX}redesc"
        rule_ops.SetName(fresh, renamed)
        rule_ops.SetDescription(fresh, redesc)

        reread = project.Object(hvo)
        assert rule_ops.GetName(reread) == renamed
        assert rule_ops.GetDescription(reread) == redesc
        concrete = cast_to_concrete(reread)
        assert concrete.Name.get_String(ws).Text == renamed
        assert concrete.Description.get_String(ws).Text == redesc
        print(
            f"[EVIDENCE] MoAdhocProhibGr hvo={hvo} "
            f"GetName={rule_ops.GetName(reread)!r} "
            f"GetDescription={rule_ops.GetDescription(reread)!r}"
        )

        rule_ops.Delete(reread)
        post = _hvos(rule_ops)
        assert hvo not in post and post == pre