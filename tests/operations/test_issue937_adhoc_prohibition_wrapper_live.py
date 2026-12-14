#
#   test_issue937_adhoc_prohibition_wrapper_live.py
#
#   Live gate for issue #937: the AdhocProhibition wrapper must read the real
#   LCM members of each concrete ad hoc prohibition class (MoAdhocProhibGr,
#   MoMorphAdhocProhib, MoAlloAdhocProhib). Each test is a create / read /
#   update / delete round trip on a tempdir copy of the Sena 3 or Target
#   backup; the real projects are never opened.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _hvos(rule_ops):
    return [int(p.Hvo) for p in rule_ops.GetAllAdhocCoProhibitions()]


def _wrapped_from_listing(rule_ops, hvo):
    """Wrap exactly what GetAllAdhocCoProhibitions() yields for ``hvo``."""
    from flexicon.code.Grammar.prohibition_collection import ProhibitionCollection

    matches = [p for p in ProhibitionCollection(rule_ops.GetAllAdhocCoProhibitions())
               if int(p.Hvo) == hvo]
    assert len(matches) == 1, f"hvo {hvo} listed {len(matches)} times"
    return matches[0]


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


def _ids(objs):
    return [int(o.Hvo) for o in objs]


@pytest.mark.requires_live_project
class TestIssue937AdhocProhibitionWrapperLive:
    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_morpheme_prohibition_wrapper_round_trip(self, sena3_sandbox):
        project = sena3_sandbox
        rule_ops = project.MorphRules
        msas, _ = _pick_msas_and_forms(project, n=3)
        assert len(msas) == 3, "Sena 3 needs at least 3 MSAs for this test"

        pre = _hvos(rule_ops)
        hvo = int(rule_ops.CreateAdhocProhibition(
            "Morpheme", items=msas[:2], adjacency=1, disabled=False).Hvo)

        # Read
        w = _wrapped_from_listing(rule_ops, hvo)
        assert w.prohibition_type == "Morpheme" and w.is_morpheme_prohibition
        assert (w.adjacency, w.disabled) == (1, False)
        assert int(w.first_item.Hvo) == int(msas[0].Hvo)
        assert _ids(w.items) == _ids(msas[:2])
        assert (w.name, w.description, w.members) == ("", "", [])
        concrete = w.as_morpheme_prohibition()
        print(f"[EVIDENCE] MoMorphAdhocProhib MorphemesRS.Count after create="
              f"{concrete.MorphemesRS.Count} (items={len(w.items)})")

        # Update through the concrete interface, then re-query and re-wrap
        concrete.Adjacency = 2
        concrete.Disabled = True
        concrete.RestOfMorphsRS.Add(msas[2])
        w2 = _wrapped_from_listing(rule_ops, hvo)
        assert (w2.adjacency, w2.disabled) == (2, True)
        assert _ids(w2.items) == _ids(msas)

        # Delete
        # Read the evidence before Delete; the object is invalid afterwards.
        updated = (f"adj={w2.adjacency} dis={w2.disabled} items={_ids(w2.items)}")
        rule_ops.Delete(project.Object(hvo))
        post = _hvos(rule_ops)
        print(f"[EVIDENCE] MoMorphAdhocProhib hvo={hvo} pre={len(pre)} "
              f"read: adj=1 dis=False items={_ids(msas[:2])} "
              f"updated: {updated} post_delete={len(post)}")
        assert hvo not in post and len(post) == len(pre)

    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_allomorph_prohibition_wrapper_round_trip(self, sena3_sandbox):
        project = sena3_sandbox
        rule_ops = project.MorphRules
        _, forms = _pick_msas_and_forms(project, n=3)
        assert len(forms) == 3, "Sena 3 needs at least 3 lexeme forms for this test"

        pre = _hvos(rule_ops)
        hvo = int(rule_ops.CreateAdhocProhibition(
            "Allomorph", items=forms[:2], adjacency=1).Hvo)

        # Read
        w = _wrapped_from_listing(rule_ops, hvo)
        assert w.prohibition_type == "Allomorph" and w.is_allomorph_prohibition
        assert w.adjacency == 1
        assert int(w.first_item.Hvo) == int(forms[0].Hvo)
        assert _ids(w.items) == _ids(forms[:2])
        assert (w.name, w.description, w.members) == ("", "", [])
        concrete = w.as_allomorph_prohibition()
        print(f"[EVIDENCE] MoAlloAdhocProhib AllomorphsRS.Count after create="
              f"{concrete.AllomorphsRS.Count} (items={len(w.items)})")

        # Update: replace the first form, append one, flip Disabled
        concrete.FirstAllomorphRA = forms[2]
        concrete.RestOfAllosRS.Add(forms[0])
        concrete.Disabled = True
        w2 = _wrapped_from_listing(rule_ops, hvo)
        expected = [forms[2], forms[1], forms[0]]
        assert int(w2.first_item.Hvo) == int(forms[2].Hvo)
        assert _ids(w2.items) == _ids(expected)
        assert w2.disabled is True

        # Delete
        # Read the evidence before Delete; the object is invalid afterwards.
        updated = (f"first={int(w2.first_item.Hvo)} items={_ids(w2.items)} "
                   f"dis={w2.disabled}")
        rule_ops.Delete(project.Object(hvo))
        post = _hvos(rule_ops)
        print(f"[EVIDENCE] MoAlloAdhocProhib hvo={hvo} pre={len(pre)} "
              f"read: adj=1 items={_ids(forms[:2])} "
              f"updated: {updated} post_delete={len(post)}")
        assert hvo not in post and len(post) == len(pre)

    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_grammatical_prohibition_wrapper_round_trip(self, target_sandbox):
        from SIL.LCModel import IMoMorphAdhocProhibFactory
        from SIL.LCModel.Core.Text import TsStringUtils

        project = target_sandbox
        rule_ops = project.MorphRules
        ws = project.project.DefaultAnalWs

        pre = _hvos(rule_ops)
        hvo = int(rule_ops.CreateAdhocProhibition(
            "Grammatical", name="TEST_937", description="TEST_937 desc",
            adjacency=1).Hvo)

        # Read
        w = _wrapped_from_listing(rule_ops, hvo)
        assert w.prohibition_type == "Grammatical" and w.is_grammatical_prohibition
        assert (w.name, w.description) == ("TEST_937", "TEST_937 desc")
        assert (w.adjacency, w.disabled) == (1, False)
        assert (w.members, w.items, w.first_item) == ([], [], None)

        # Update: rename, disable, and give the group an owned member
        concrete = w.as_grammatical_prohibition()
        concrete.Name.set_String(ws, TsStringUtils.MakeString("TEST_937 renamed", ws))
        concrete.Disabled = True
        factory = project.project.ServiceLocator.GetService(IMoMorphAdhocProhibFactory)
        child = factory.Create()
        concrete.MembersOC.Add(child)
        child_hvo = int(child.Hvo)

        w2 = _wrapped_from_listing(rule_ops, hvo)
        assert w2.name == "TEST_937 renamed"
        assert w2.disabled is True
        assert [(int(m.Hvo), m.prohibition_type) for m in w2.members] == [
            (child_hvo, "Morpheme")]

        # Delete (the owned member goes with the group)
        # Read the evidence before Delete; the object is invalid afterwards.
        updated = (f"name={w2.name!r} dis={w2.disabled} "
                   f"members={[(int(m.Hvo), m.class_type) for m in w2.members]}")
        rule_ops.Delete(project.Object(hvo))
        post = _hvos(rule_ops)
        print(f"[EVIDENCE] MoAdhocProhibGr hvo={hvo} pre={len(pre)} "
              f"read: name=TEST_937 adj=1 members=0 "
              f"updated: {updated} post_delete={len(post)}")
        assert hvo not in post and len(post) == len(pre)
