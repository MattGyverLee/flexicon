#
#   test_collection_membership_live.py
#
#   Live gates for Members, one per collection kind (OS, OC, RS, RC), on a
#   sandbox copy of Target (decision record
#   docs/decisions/01-collection-membership.md, issue #894).
#
#   Each gate drives Members over a real LCM collection with a second
#   pythonnet proxy of a member (project.Object(hvo)), so it proves the two
#   things the offline fake cannot: ToHvoArray() through pythonnet, and that
#   the collection's own proxy is what reaches Remove. Results are read back
#   from the LCM by enumerating the collection, not through Members.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon.code.FLExProject import FP_ParameterError
from flexicon.code.lcm_casting import cast_to_concrete
from flexicon.code.Shared.collection_membership import Members

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_894_"


def _hvos(collection):
    """Member HVOs read back by enumeration, independent of ToHvoArray."""
    return [int(member.Hvo) for member in collection]


class TestMembersLiveOwningSequence:
    @pytest.mark.live_phase("Members", "modify")
    def test_os_lookup_move_and_remove_through_a_second_proxy(
            self, target_sandbox):
        project = target_sandbox
        entry = project.LexEntry.Create(f"{TEST_PREFIX}os",
                                        create_blank_sense=False)
        a = project.Senses.Create(entry, f"{TEST_PREFIX}a")
        b = project.Senses.Create(entry, f"{TEST_PREFIX}b")
        c = project.Senses.Create(entry, f"{TEST_PREFIX}c")
        a_hvo, b_hvo, c_hvo = int(a.Hvo), int(b.Hvo), int(c.Hvo)
        assert _hvos(entry.SensesOS) == [a_hvo, b_hvo, c_hvo]

        members = Members(entry.SensesOS, kind="OS", name="SensesOS")
        bare_c = project.Object(c_hvo)
        assert members.index_of(bare_c) == 2
        assert members.contains(b_hvo) is True
        assert int(members.get(bare_c).Hvo) == c_hvo

        with project.Transaction("TEST Members OS move_to"):
            members.move_to(bare_c, 0)
        assert _hvos(entry.SensesOS) == [c_hvo, a_hvo, b_hvo]

        with project.Transaction("TEST Members OS move_to forward"):
            members.move_to(project.Object(c_hvo), 2)
        assert _hvos(entry.SensesOS) == [a_hvo, b_hvo, c_hvo]

        with project.Transaction("TEST Members OS remove"):
            members.remove(project.Object(b_hvo))
        assert _hvos(entry.SensesOS) == [a_hvo, c_hvo]

        with pytest.raises(FP_ParameterError, match="not a member of SensesOS"):
            members.remove(b_hvo)
        assert _hvos(entry.SensesOS) == [a_hvo, c_hvo]


class TestMembersLiveOwningCollection:
    @pytest.mark.live_phase("Members", "modify")
    def test_oc_lookup_and_remove_through_a_second_proxy(self, target_sandbox):
        project = target_sandbox
        wf = project.Wordforms.Create(f"{TEST_PREFIX}oc")
        first = project.WfiAnalyses.Create(wf)
        second = project.WfiAnalyses.Create(wf)
        first_hvo, second_hvo = int(first.Hvo), int(second.Hvo)
        assert sorted(_hvos(wf.AnalysesOC)) == sorted([first_hvo, second_hvo])

        members = Members(wf.AnalysesOC, kind="OC", name="AnalysesOC")
        bare_second = project.Object(second_hvo)
        assert members.contains(bare_second) is True
        assert int(members.get(bare_second).Hvo) == second_hvo
        assert int(members.require(first_hvo).Hvo) == first_hvo

        with project.Transaction("TEST Members OC remove"):
            members.remove(bare_second)
        assert _hvos(wf.AnalysesOC) == [first_hvo]

        with pytest.raises(FP_ParameterError,
                           match="not a member of AnalysesOC"):
            members.remove(second_hvo)
        assert _hvos(wf.AnalysesOC) == [first_hvo]


class TestMembersLiveReferenceSequence:
    @pytest.mark.live_phase("Members", "modify")
    def test_rs_keeps_duplicates_and_removes_through_a_second_proxy(
            self, target_sandbox):
        project = target_sandbox
        text = project.Texts.Create(f"{TEST_PREFIX}rs")
        para = project.Paragraphs.Create(text, f"{TEST_PREFIX}words")
        seg = list(project.Segments.GetAll(para))[0]
        wf_a = project.Wordforms.Create(f"{TEST_PREFIX}rs_a")
        wf_b = project.Wordforms.Create(f"{TEST_PREFIX}rs_b")
        a_hvo, b_hvo = int(wf_a.Hvo), int(wf_b.Hvo)
        start = _hvos(seg.AnalysesRS)

        members = Members(seg.AnalysesRS, kind="RS", name="AnalysesRS")
        with project.Transaction("TEST Members RS add"):
            members.add(wf_a)
            members.add(project.Object(a_hvo))  # duplicate: legal in RS
        assert _hvos(seg.AnalysesRS) == start + [a_hvo, a_hvo]

        with project.Transaction("TEST Members RS insert_after"):
            members.insert_after(project.Object(a_hvo), wf_b)
        assert _hvos(seg.AnalysesRS) == start + [a_hvo, b_hvo, a_hvo]

        with project.Transaction("TEST Members RS remove"):
            members.remove(project.Object(a_hvo))
        assert _hvos(seg.AnalysesRS) == start + [b_hvo, a_hvo]

        with project.Transaction("TEST Members RS remove absent"):
            members.remove(project.Object(b_hvo))
            members.remove(project.Object(b_hvo))  # absent now: no-op
        assert _hvos(seg.AnalysesRS) == start + [a_hvo]


class TestMembersLiveReferenceCollection:
    @pytest.mark.live_phase("Members", "modify")
    def test_rc_is_a_set_and_removes_through_a_second_proxy(
            self, target_sandbox):
        project = target_sandbox
        entry = project.LexEntry.Create(f"{TEST_PREFIX}rc")
        allomorph = cast_to_concrete(entry.LexemeFormOA)
        env_a = project.Environments.Create(f"{TEST_PREFIX}env_a")
        env_b = project.Environments.Create(f"{TEST_PREFIX}env_b")
        a_hvo, b_hvo = int(env_a.Hvo), int(env_b.Hvo)
        assert _hvos(allomorph.PhoneEnvRC) == []

        members = Members(allomorph.PhoneEnvRC, kind="RC", name="PhoneEnvRC")
        with project.Transaction("TEST Members RC add"):
            members.add(env_a)
            members.add(project.Object(a_hvo))  # present: no-op
            members.add(env_b)
        assert sorted(_hvos(allomorph.PhoneEnvRC)) == sorted([a_hvo, b_hvo])
        assert members.contains(project.Object(b_hvo)) is True

        with project.Transaction("TEST Members RC remove"):
            members.remove(project.Object(a_hvo))
            members.remove(project.Object(a_hvo))  # absent now: no-op
        assert _hvos(allomorph.PhoneEnvRC) == [b_hvo]
