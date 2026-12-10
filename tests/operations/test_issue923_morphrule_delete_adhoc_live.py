#
#   test_issue923_morphrule_delete_adhoc_live.py
#
#   Live gate for issue #923: MorphRuleOperations.Delete must remove each of
#   the three ad hoc prohibition kinds (real LCM class names MoAdhocProhibGr,
#   MoMorphAdhocProhib, MoAlloAdhocProhib). Runs on a tempdir copy of the
#   Target backup; the real Target is never touched.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


@pytest.mark.requires_live_project
class TestIssue923MorphRuleDeleteAdhocLive:
    @pytest.mark.live_phase("MorphRuleOperations", "delete")
    @pytest.mark.parametrize(
        "kind,class_name",
        [
            ("Grammatical", "MoAdhocProhibGr"),
            ("Morpheme", "MoMorphAdhocProhib"),
            ("Allomorph", "MoAlloAdhocProhib"),
        ],
    )
    def test_delete_removes_adhoc_prohibition(self, target_sandbox, kind, class_name):
        rule_ops = target_sandbox.MorphRules

        # Created through the #935 wrapper rather than raw factories.
        created = rule_ops.CreateAdhocProhibition(kind)
        hvo = int(created.Hvo)

        def hvos():
            return [int(p.Hvo) for p in rule_ops.GetAllAdhocCoProhibitions()]

        # Pre-state, read back from the LCM.
        pre = hvos()
        assert hvo in pre
        assert target_sandbox.Object(hvo).ClassName == class_name

        rule_ops.Delete(target_sandbox.Object(hvo))

        # Post-state, re-queried.
        post = hvos()
        print(f"[EVIDENCE] {class_name}: pre={len(pre)} post={len(post)} hvo={hvo}")
        assert hvo not in post
        assert len(post) == len(pre) - 1
