#
#   test_hierarchical_importer_972_973_live.py
#
#   Live write-path verification for issues #972 / #973:
#   - #972: HierarchicalImporter creates sibling senses in source order.
#   - #973: entries, senses, examples, parts of speech and semantic domains
#     it creates keep their source GUID, so a re-run creates nothing; and
#     LexEntry / Senses / Examples / POS / SemanticDomains .Create(guid=)
#     keep a given GUID (and still work with guid=None).
#
#   Source: sena3_sandbox (populated, read only here).
#   Target: target_sandbox (a tempdir copy -- nothing can leak).
#   Every value is read back from the LCM after the write.
#
#   Run with:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/test_hierarchical_importer_972_973_live.py -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import logging

import pytest

pytestmark = pytest.mark.requires_live_project

NOT_KEPT = ("NOT preserved", "created under a new GUID")


def _alts(project, multistring):
    """{ws_id: text} for every non-empty alternative of an LCM multistring."""
    wsf = project.project.WritingSystemFactory
    out = {}
    for handle in multistring.AvailableWritingSystemIds:
        text = multistring.get_String(handle).Text
        if text:
            out[wsf.GetStrFromWs(handle)] = text
    return out


def _in_target(project, guid):
    """The object with this GUID, cast to its concrete interface, or None."""
    from flexicon.code.exceptions import FP_ParameterError
    from flexicon.code.lcm_casting import cast_to_concrete

    try:
        obj = project.Object(guid)
    except FP_ParameterError:
        return None
    return cast_to_concrete(obj) if obj is not None else None


def _guids(seq):
    return [str(o.Guid) for o in seq]


def _sense_pos(sense):
    """GUID of the part of speech on a sense's stem MSA, or None."""
    from flexicon.code.lcm_casting import cast_to_concrete

    msa = sense.MorphoSyntaxAnalysisRA
    if msa is None:
        return None
    pos = getattr(cast_to_concrete(msa), "PartOfSpeechRA", None)
    return str(pos.Guid) if pos is not None else None


def _all_pos(project):
    found, todo = [], list(project.lp.PartsOfSpeechOA.PossibilitiesOS)
    while todo:
        pos = todo.pop()
        found.append(str(pos.Guid))
        todo.extend(pos.SubPossibilitiesOS)
    return found


def _simple(project, entry, target_ws_ids):
    """Entry whose senses all have a gloss Target can hold, no subsenses,
    no examples/alternate forms/pronunciations (so nothing is skipped by #939)."""
    if not project.LexEntry.GetLexemeForm(entry):
        return False
    if entry.AlternateFormsOS.Count or entry.PronunciationsOS.Count or entry.EtymologyOS.Count:
        return False
    for sense in entry.SensesOS:
        if sense.SensesOS.Count or sense.ExamplesOS.Count:
            return False
        if not set(_alts(project, sense.Gloss)) & target_ws_ids:
            return False
    return True


def _no_guid_loss(caplog):
    lost = [r.getMessage() for r in caplog.records if any(m in r.getMessage() for m in NOT_KEPT)]
    assert not lost, lost


class TestImporterOrderAndGuids:
    @pytest.mark.live_phase("HierarchicalImporter", "add")
    def test_senses_keep_source_order_and_guids_and_rerun_creates_nothing(self, sena3_sandbox, target_sandbox, caplog):
        from flexicon.sync import HierarchicalImporter

        caplog.set_level(logging.WARNING)
        target_ws_ids = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
        source = None
        for entry in sena3_sandbox.LexiconAllEntries():
            sense_guids = _guids(entry.SensesOS)
            if (
                len(sense_guids) >= 2
                and sense_guids != sorted(sense_guids)  # GUID order differs from source order
                and _in_target(target_sandbox, str(entry.Guid)) is None
                and _simple(sena3_sandbox, entry, target_ws_ids)
            ):
                source = entry
                break
        if source is None:
            pytest.fail("Sena 3 has no simple entry whose sense GUID order differs from its sense order")
        source_guid, source_senses = str(source.Guid), _guids(source.SensesOS)
        entries_before = len(list(target_sandbox.LexiconAllEntries()))
        print(f"[INFO] pre-state: source entry {source_guid} senses {source_senses}; "
              f"sorted {sorted(source_senses)}; target entries {entries_before}; in target: False")

        result = HierarchicalImporter(sena3_sandbox, target_sandbox).import_with_dependencies("LexEntry", [source_guid])
        assert result.num_errors == 0, [e.error_message for e in result.errors]

        # Read back: the entry is in the target under the SOURCE GUID (#973)...
        target_entry = _in_target(target_sandbox, source_guid)
        assert target_entry is not None, "entry not found under its source GUID"
        target_senses = _guids(target_entry.SensesOS)
        print(f"[INFO] post-state: target entry {target_entry.Guid} senses {target_senses}")
        # ...and its senses carry the source GUIDs, in source order (#972).
        assert target_senses == source_senses
        _no_guid_loss(caplog)

        # Re-run with a fresh importer: nothing is created twice (#973).
        rerun = HierarchicalImporter(sena3_sandbox, target_sandbox).import_with_dependencies("LexEntry", [source_guid])
        entries_after = len(list(target_sandbox.LexiconAllEntries()))
        print(f"[INFO] re-run: created {rerun.num_created}; target entries {entries_before} -> {entries_after}")
        assert rerun.num_errors == 0, [e.error_message for e in rerun.errors]
        assert rerun.num_created == 0
        assert entries_after == entries_before + 1
        assert _guids(_in_target(target_sandbox, source_guid).SensesOS) == source_senses

    @pytest.mark.live_phase("HierarchicalImporter", "add")
    def test_shared_pos_imported_in_separate_runs_is_created_once(self, sena3_sandbox, target_sandbox, caplog):
        from flexicon.sync import HierarchicalImporter

        caplog.set_level(logging.WARNING)
        target_ws_ids = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
        by_pos = {}
        for entry in sena3_sandbox.LexiconAllEntries():
            if not entry.SensesOS.Count or not _simple(sena3_sandbox, entry, target_ws_ids):
                continue
            poses = {_sense_pos(s) for s in entry.SensesOS}
            if len(poses) != 1 or None in poses:
                continue
            pos = poses.pop()
            if _in_target(target_sandbox, pos) is None and _in_target(target_sandbox, str(entry.Guid)) is None:
                by_pos.setdefault(pos, []).append(entry)
        pair = next((entries[:2] for entries in by_pos.values() if len(entries) >= 2), None)
        if pair is None:
            pytest.fail("Sena 3 has no two simple entries sharing a part of speech Target lacks")
        pos_guid = _sense_pos(pair[0].SensesOS[0])
        pos_before = _all_pos(target_sandbox)
        print(f"[INFO] pre-state: entries {_guids(pair)} share POS {pos_guid}; in target: False; "
              f"target POS count {len(pos_before)}")

        r1 = HierarchicalImporter(sena3_sandbox, target_sandbox).import_with_dependencies("LexEntry", [str(pair[0].Guid)])
        after_1 = _all_pos(target_sandbox)
        r2 = HierarchicalImporter(sena3_sandbox, target_sandbox).import_with_dependencies("LexEntry", [str(pair[1].Guid)])
        after_2 = _all_pos(target_sandbox)
        print(f"[INFO] post-state: POS count {len(pos_before)} -> {len(after_1)} -> {len(after_2)}; "
              f"POS {pos_guid} in target: {pos_guid in after_2}")

        assert r1.num_errors + r2.num_errors == 0, [e.error_message for e in r1.errors + r2.errors]
        assert pos_guid in after_1  # created under its source GUID
        assert sorted(after_2) == sorted(after_1)  # run 2 created no POS
        target_e2 = _in_target(target_sandbox, str(pair[1].Guid))
        assert {_sense_pos(s) for s in target_e2.SensesOS} == {pos_guid}  # linked to run 1's POS
        _no_guid_loss(caplog)


class TestCreateGuidParameter:
    @pytest.mark.live_phase("Create guid=", "add")
    def test_create_keeps_a_given_guid_and_works_without_one(self, target_sandbox, caplog):
        from System import Guid

        caplog.set_level(logging.WARNING)
        p = target_sandbox

        def fresh():
            return str(Guid.NewGuid())

        def check(obj, guid, owner_hvo, seq):
            back = p.Object(guid)  # re-query from the LCM
            assert str(back.Guid) == guid and back.Hvo == obj.Hvo
            assert back.Owner.Hvo == owner_hvo
            assert sum(1 for o in seq if o.Hvo == obj.Hvo) == 1  # attached exactly once

        # guid=None: unchanged behaviour (new GUID, attached once)
        e0 = p.LexEntry.Create("TEST_973_plain", create_blank_sense=False)
        s0 = p.Senses.Create(e0, "TEST plain")
        x0 = p.Examples.Create(s0, "TEST plain example")
        pos0 = p.POS.Create("TEST_973_POS_plain", "T9P")
        sd0 = p.SemanticDomains.Create("TEST_973_SD_plain", "999.9731")
        assert [o.Hvo for o in e0.SensesOS] == [s0.Hvo] and [o.Hvo for o in s0.ExamplesOS] == [x0.Hvo]
        assert pos0.Owner.Hvo == p.lp.PartsOfSpeechOA.Hvo and sd0.Owner.Hvo == p.lp.SemanticDomainListOA.Hvo

        # guid given: kept, owned, attached once
        g = {k: fresh() for k in ("e", "s", "sub", "x", "pos", "subpos", "sd", "subsd", "allo", "pron", "etym")}
        e1 = p.LexEntry.Create("TEST_973_guid", create_blank_sense=False, guid=g["e"])
        assert str(p.Object(g["e"]).Guid) == g["e"]
        s1 = p.Senses.Create(e1, "TEST guid", guid=g["s"])
        check(s1, g["s"], e1.Hvo, e1.SensesOS)
        sub1 = p.Senses.Create(s1, "TEST guid sub", guid=g["sub"])
        check(sub1, g["sub"], s1.Hvo, s1.SensesOS)
        x1 = p.Examples.Create(s1, "TEST guid example", guid=g["x"])
        check(x1, g["x"], s1.Hvo, s1.ExamplesOS)
        pos1 = p.POS.Create("TEST_973_POS_guid", "T9G", guid=g["pos"])
        check(pos1, g["pos"], p.lp.PartsOfSpeechOA.Hvo, p.lp.PartsOfSpeechOA.PossibilitiesOS)
        subpos = p.POS.Create("TEST_973_POS_sub", "T9S", parent=pos1, guid=g["subpos"])
        check(subpos, g["subpos"], pos1.Hvo, pos1.SubPossibilitiesOS)
        sd1 = p.SemanticDomains.Create("TEST_973_SD_guid", "999.9732", guid=g["sd"])
        check(sd1, g["sd"], p.lp.SemanticDomainListOA.Hvo, p.lp.SemanticDomainListOA.PossibilitiesOS)
        subsd = p.SemanticDomains.Create("TEST_973_SD_sub", "999.9732.1", parent=sd1, guid=g["subsd"])
        check(subsd, g["subsd"], sd1.Hvo, sd1.SubPossibilitiesOS)
        allo1 = p.Allomorphs.Create(e1, "TEST_973_alt", guid=g["allo"])
        check(allo1, g["allo"], e1.Hvo, e1.AlternateFormsOS)
        pron1 = p.Pronunciations.Create(e1, "tɛst973", guid=g["pron"])
        check(pron1, g["pron"], e1.Hvo, e1.PronunciationsOS)
        etym1 = p.Etymology.Create(e1, source="Latin", form="test973", guid=g["etym"])
        check(etym1, g["etym"], e1.Hvo, e1.EtymologyOS)
        print(f"[INFO] post-state: created with kept GUIDs {g}")
        _no_guid_loss(caplog)

    def test_probe_guid_overloads_of_guidless_factories(self, target_sandbox):
        """Read-only reflection for #978: does the CONCRETE factory class
        have a Create(Guid) the interface does not list? Records, never fails."""
        from SIL.LCModel import (
            ILexEtymologyFactory,
            ILexPronunciationFactory,
            IMoAffixAllomorphFactory,
            IMoStemAllomorphFactory,
        )

        locator = target_sandbox.project.ServiceLocator
        for iface in (IMoStemAllomorphFactory, IMoAffixAllomorphFactory, ILexPronunciationFactory, ILexEtymologyFactory):
            factory = locator.GetService(iface)
            sigs = sorted(
                "Create(" + ", ".join(prm.ParameterType.Name for prm in m.GetParameters()) + ")"
                for m in factory.GetType().GetMethods()
                if m.Name == "Create"
            )
            print(f"[INFO] {iface.__name__} -> {factory.GetType().FullName}: {sigs}")
