#
#   test_issue968_wrapper_setattr_live.py
#
#   Live gate for issue #968: assigning an LCM property on an
#   LCMObjectWrapper must write through to the LCM object, not create a
#   shadowing Python attribute. Runs only on a tempdir copy of the Sena 3
#   backup (sena3_sandbox); the real projects are never opened.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _fresh(rule_ops, hvo):
    """A brand-new wrapper for ``hvo``, re-queried from the listing."""
    from flexicon.code.Grammar.prohibition_collection import ProhibitionCollection

    matches = [p for p in ProhibitionCollection(rule_ops.GetAllAdhocCoProhibitions())
               if int(p.Hvo) == hvo]
    assert len(matches) == 1, f"hvo {hvo} listed {len(matches)} times"
    return matches[0]


def _raw_value(project, hvo, name):
    """Read ``name`` from a freshly cast raw LCM object (no wrapper)."""
    from flexicon.code.lcm_casting import cast_to_concrete

    return getattr(cast_to_concrete(project.Object(hvo)), name)


@pytest.mark.requires_live_project
class TestIssue968WrapperSetattrLive:
    @pytest.mark.live_phase("MorphRuleOperations", "modify")
    def test_wrapper_assignment_writes_through(self, sena3_sandbox):
        project = sena3_sandbox
        rule_ops = project.MorphRules
        msas = []
        for entry in project.LexiconAllEntries():
            msas.extend(entry.MorphoSyntaxAnalysesOC)
            if len(msas) >= 2:
                break
        assert len(msas) >= 2, "Sena 3 needs at least 2 MSAs for this test"

        hvo = int(rule_ops.CreateAdhocProhibition(
            "Morpheme", items=msas[:2], adjacency=1, disabled=False).Hvo)
        try:
            w = _fresh(rule_ops, hvo)

            # 1. Concrete-interface property (IMoMorphAdhocProhib.Adjacency)
            pre_adj = int(_raw_value(project, hvo, "Adjacency"))
            w.Adjacency = 2
            assert "Adjacency" not in w.__dict__
            post_adj_raw = int(_raw_value(project, hvo, "Adjacency"))
            post_adj_fresh = int(_fresh(rule_ops, hvo).adjacency)
            print(f"[EVIDENCE] Adjacency pre={pre_adj} post_raw={post_adj_raw} "
                  f"post_fresh_wrapper={post_adj_fresh}")
            assert (pre_adj, post_adj_raw, post_adj_fresh) == (1, 2, 2)

            # 2. Disabled (on the base IMoAdhocProhib interface)
            pre_dis = bool(_raw_value(project, hvo, "Disabled"))
            w.Disabled = not pre_dis
            assert "Disabled" not in w.__dict__
            post_dis_raw = bool(_raw_value(project, hvo, "Disabled"))
            post_dis_fresh = bool(_fresh(rule_ops, hvo).disabled)
            print(f"[EVIDENCE] Disabled pre={pre_dis} post_raw={post_dis_raw} "
                  f"post_fresh_wrapper={post_dis_fresh}")
            assert post_dis_raw is (not pre_dis) and post_dis_fresh is (not pre_dis)

            # 3. Read-only LCM property: the pythonnet error propagates and
            #    nothing lands on the wrapper.
            with pytest.raises(Exception) as excinfo:
                w.Hvo = 1
            print(f"[EVIDENCE] Hvo assignment raised "
                  f"{type(excinfo.value).__name__}: {excinfo.value}")
            assert "Hvo" not in w.__dict__
            assert int(w.Hvo) == hvo
            assert int(_raw_value(project, hvo, "Hvo")) == hvo

            # 4. Unknown name (typo): AttributeError, nothing anywhere.
            with pytest.raises(AttributeError) as excinfo:
                w.Adjecency = 2
            print(f"[EVIDENCE] typo assignment raised AttributeError: {excinfo.value}")
            assert "Adjecency" not in w.__dict__
            assert not hasattr(w.lcm_object, "Adjecency")
            assert int(_raw_value(project, hvo, "Adjacency")) == 2
        finally:
            rule_ops.Delete(project.Object(hvo))
        assert hvo not in [int(p.Hvo) for p in rule_ops.GetAllAdhocCoProhibitions()]
