#
#   test_issue935_create_adhoc_prohibition_live.py
#
#   Live gate for issue #935: MorphRuleOperations.CreateAdhocProhibition must
#   create each of the three ad hoc prohibition kinds (real LCM classes
#   MoAdhocProhibGr, MoMorphAdhocProhib, MoAlloAdhocProhib), persist the
#   per-kind members, and pair with Delete. Runs on tempdir copies of the
#   Sena 3 / Target backups; real projects are never touched.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _hvos(rule_ops):
    return [int(p.Hvo) for p in rule_ops.GetAllAdhocCoProhibitions()]


def _pick_msas_and_forms(project, n=3):
    msas, forms = [], []
    for entry in project.LexiconAllEntries():
        for msa in entry.MorphoSyntaxAnalysesOC:
            msas.append(msa)
        if entry.LexemeFormOA is not None:
            forms.append(entry.LexemeFormOA)
        if len(msas) >= n and len(forms) >= n:
            break
    return msas[:n], forms[:n]


@pytest.mark.requires_live_project
class TestIssue935CreateAdhocProhibitionLive:
    @pytest.mark.live_phase("MorphRuleOperations", "add")
    def test_morpheme_prohibition_round_trip(self, sena3_sandbox):
        project = sena3_sandbox
        rule_ops = project.MorphRules
        msas, _ = _pick_msas_and_forms(project)
        assert len(msas) >= 3, "Sena 3 needs at least 3 MSAs for this test"

        pre = _hvos(rule_ops)
        created = rule_ops.CreateAdhocProhibition(
            "Morpheme", items=msas, adjacency=2, disabled=True
        )
        hvo = int(created.Hvo)

        # Re-query from the LCM; do not trust the returned object.
        fresh = project.Object(hvo)
        assert fresh.ClassName == "MoMorphAdhocProhib"
        from flexicon.code.lcm_casting import cast_to_concrete

        fresh = cast_to_concrete(fresh)
        post_create = _hvos(rule_ops)
        assert hvo in post_create and len(post_create) == len(pre) + 1
        assert int(fresh.FirstMorphemeRA.Hvo) == int(msas[0].Hvo)
        assert [int(m.Hvo) for m in fresh.RestOfMorphsRS] == [int(m.Hvo) for m in msas[1:]]
        assert int(fresh.Adjacency) == 2
        assert bool(fresh.Disabled) is True

        rule_ops.Delete(project.Object(hvo))
        post_delete = _hvos(rule_ops)
        print(
            f"[EVIDENCE] MoMorphAdhocProhib pre={len(pre)} created={len(post_create)} "
            f"deleted={len(post_delete)} hvo={hvo} members={len(msas)} adjacency=2 disabled=True"
        )
        assert hvo not in post_delete and len(post_delete) == len(pre)

    @pytest.mark.live_phase("MorphRuleOperations", "add")
    def test_allomorph_prohibition_round_trip(self, sena3_sandbox):
        project = sena3_sandbox
        rule_ops = project.MorphRules
        _, forms = _pick_msas_and_forms(project)
        assert len(forms) >= 3, "Sena 3 needs at least 3 lexeme forms for this test"

        pre = _hvos(rule_ops)
        created = rule_ops.CreateAdhocProhibition("MoAlloAdhocProhib", items=forms, adjacency=1)
        hvo = int(created.Hvo)

        from flexicon.code.lcm_casting import cast_to_concrete

        fresh = project.Object(hvo)
        assert fresh.ClassName == "MoAlloAdhocProhib"
        fresh = cast_to_concrete(fresh)
        post_create = _hvos(rule_ops)
        assert hvo in post_create and len(post_create) == len(pre) + 1
        assert int(fresh.FirstAllomorphRA.Hvo) == int(forms[0].Hvo)
        assert [int(f.Hvo) for f in fresh.RestOfAllosRS] == [int(f.Hvo) for f in forms[1:]]
        assert int(fresh.Adjacency) == 1

        rule_ops.Delete(project.Object(hvo))
        post_delete = _hvos(rule_ops)
        print(
            f"[EVIDENCE] MoAlloAdhocProhib pre={len(pre)} created={len(post_create)} "
            f"deleted={len(post_delete)} hvo={hvo} members={len(forms)} adjacency=1"
        )
        assert hvo not in post_delete and len(post_delete) == len(pre)

    @pytest.mark.live_phase("MorphRuleOperations", "add")
    def test_grammatical_prohibition_round_trip(self, target_sandbox):
        project = target_sandbox
        rule_ops = project.MorphRules
        ws = project.project.DefaultAnalWs

        pre = _hvos(rule_ops)
        created = rule_ops.CreateAdhocProhibition(
            "Grammatical", name="TEST_gr", description="TEST_gr desc", adjacency=1
        )
        hvo = int(created.Hvo)

        from flexicon.code.lcm_casting import cast_to_concrete

        fresh = project.Object(hvo)
        assert fresh.ClassName == "MoAdhocProhibGr"
        fresh = cast_to_concrete(fresh)
        post_create = _hvos(rule_ops)
        assert hvo in post_create and len(post_create) == len(pre) + 1
        assert fresh.Name.get_String(ws).Text == "TEST_gr"
        assert fresh.Description.get_String(ws).Text == "TEST_gr desc"
        assert int(fresh.Adjacency) == 1

        rule_ops.Delete(project.Object(hvo))
        post_delete = _hvos(rule_ops)
        print(
            f"[EVIDENCE] MoAdhocProhibGr pre={len(pre)} created={len(post_create)} "
            f"deleted={len(post_delete)} hvo={hvo} name=TEST_gr adjacency=1"
        )
        assert hvo not in post_delete and len(post_delete) == len(pre)

    @pytest.mark.live_phase("MorphRuleOperations", "add")
    @pytest.mark.parametrize("kind,class_name", [
        ("Grammatical", "MoAdhocProhibGr"),
        ("Morpheme", "MoMorphAdhocProhib"),
        ("Allomorph", "MoAlloAdhocProhib"),
    ])
    def test_empty_prohibition_each_kind_on_target(self, target_sandbox, kind, class_name):
        project = target_sandbox
        rule_ops = project.MorphRules
        pre = _hvos(rule_ops)
        hvo = int(rule_ops.CreateAdhocProhibition(kind).Hvo)
        assert project.Object(hvo).ClassName == class_name
        assert hvo in _hvos(rule_ops)
        rule_ops.Delete(project.Object(hvo))
        post = _hvos(rule_ops)
        print(f"[EVIDENCE] empty {class_name} pre={len(pre)} post={len(post)} hvo={hvo}")
        assert hvo not in post and len(post) == len(pre)
