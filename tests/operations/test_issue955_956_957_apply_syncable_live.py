#
#   test_issue955_956_957_apply_syncable_live.py
#
#   Class: TestApplySyncableLive
#          Live verification for three ApplySyncableProperties fixes:
#          - #955: a *RA reference given as a GUID string is resolved in
#            the target project and assigned (MorphTypeRA), a stem/affix
#            mismatch and a GUID the target lacks are refused, unchanged.
#          - #956: LexEntry's LexemeForm key reaches LexemeFormOA.Form,
#            in the ws_map'ed writing system.
#          - #957: single-string (ITsString) fields -- a sense's Source and
#            ScientificName, an entry's ImportResidue, an example's
#            Reference -- keep their writing system: a Sena 3 'seh' value
#            mapped to Target 'etu' is written in 'etu', NOT Target's
#            default analysis WS 'en'.
#
#   Projects: sena3_sandbox and target_sandbox ONLY (fresh tempdir copies of
#   the .fwbackup fixtures) -- never the in-place Sena 3 or Target.
#
#   Live inventory (from the #891 live test, 2026-12-10):
#     Sena 3: en, pt, seh, seh-fonipa-x-etic; default analysis 'pt'.
#     Target: en, etu; default analysis 'en'.
#
#   Every value asserted is re-read from the LCM after the write.
#
#   Invocation (never bare `pytest` -- see tests/LIVE_TESTING.md):
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue955_956_957_apply_syncable_live.py \
#         -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_955_"
MISSING_GUID = "0badf00d-0000-4000-8000-000000000955"


def _ws_handles(project):
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _concrete(project, obj):
    from flexicon.code.lcm_casting import cast_to_concrete

    return cast_to_concrete(project.Object(str(obj.Guid)))


def _morph_type(project, tag_name):
    from SIL.LCModel import MoMorphTypeTags

    from flexicon.code.lcm_casting import cast_to_concrete

    return cast_to_concrete(project.Object(getattr(MoMorphTypeTags, tag_name)))


def _ts(tss):
    """(text, ws handle) read straight from an LCM ITsString."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    if tss is None:
        return (None, None)
    tss = ITsString(tss)
    if not tss.Text:
        return (tss.Text, None)
    return (tss.Text, tss.get_Properties(0).GetIntPropValues(1, 0)[0])


def _first_sense(entry):
    for sense in entry.SensesOS:
        return sense
    pytest.fail("LexEntry.Create made no sense")


class TestApplySyncableLive:
    @pytest.mark.live_phase("LexEntryOperations", "modify")
    def test_955_morph_type_guid_resolved_and_guarded(self, sena3_sandbox, target_sandbox):
        """#955: a suffix MorphTypeRA GUID from Sena 3's GetSyncableProperties
        is resolved to Target's own morph type by a DIRECT
        ApplySyncableProperties call (no copy_properties workaround). A stem
        GUID on an affix allomorph, and an unknown GUID, change nothing."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        suffix_guid = str(_morph_type(tgt_project, "kguidMorphSuffix").Guid)
        prefix_guid = str(_morph_type(tgt_project, "kguidMorphPrefix").Guid)
        stem_guid = str(_morph_type(tgt_project, "kguidMorphStem").Guid)

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}src_allo")
        src = src_project.Allomorphs.Create(
            src_entry, f"{TEST_PREFIX}src_allo", _morph_type(src_project, "kguidMorphSuffix")
        )
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}tgt_allo")
        tgt = tgt_project.Allomorphs.Create(
            tgt_entry, f"{TEST_PREFIX}tgt_allo", _morph_type(tgt_project, "kguidMorphPrefix")
        )
        tgt_sense = _first_sense(tgt_entry)
        try:
            props = src_project.Allomorphs.GetSyncableProperties(src)
            print(f"\n[INFO] source MorphTypeRA: {props['MorphTypeRA']}")
            pre = str(_concrete(tgt_project, tgt).MorphTypeRA.Guid)
            print(f"[INFO] #955 pre-state MorphTypeRA: {pre}")
            assert pre == prefix_guid

            tgt_project.Allomorphs.ApplySyncableProperties(tgt, {"MorphTypeRA": props["MorphTypeRA"]})
            post = str(_concrete(tgt_project, tgt).MorphTypeRA.Guid)
            print(f"[INFO] #955 post-state MorphTypeRA: {post}")
            assert post == suffix_guid

            # Guard: a stem morph type on an affix allomorph is refused.
            tgt_project.Allomorphs.ApplySyncableProperties(tgt, {"MorphTypeRA": stem_guid})
            guarded = str(_concrete(tgt_project, tgt).MorphTypeRA.Guid)
            print(f"[INFO] #955 after stem GUID on affix: {guarded}")
            assert guarded == suffix_guid

            # A GUID the target lacks: warning, reference unchanged.
            pre_status = _concrete(tgt_project, tgt_sense).StatusRA
            tgt_project.Senses.ApplySyncableProperties(tgt_sense, {"StatusRA": MISSING_GUID})
            post_status = _concrete(tgt_project, tgt_sense).StatusRA
            print(f"[INFO] #955 StatusRA with unknown GUID: {pre_status} -> {post_status}")
            assert post_status is None and pre_status is None
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("LexEntryOperations", "modify")
    def test_956_lexeme_form_written_with_ws_map(self, sena3_sandbox, target_sandbox):
        """#956: a Sena 3 entry's LexemeForm ({'seh': ...}) is written to the
        Target entry's LexemeFormOA.Form in 'etu' via ws_map."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        tgt_handles = _ws_handles(tgt_project)
        assert "seh" not in tgt_handles and "etu" in tgt_handles

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}kuda")
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}old")
        try:
            props = src_project.LexEntry.GetSyncableProperties(src_entry)
            print(f"\n[INFO] source LexemeForm: {props['LexemeForm']}")
            assert props["LexemeForm"].get("seh") == f"{TEST_PREFIX}kuda"

            def _read():
                entry = _concrete(tgt_project, tgt_entry)
                return _ts(entry.LexemeFormOA.Form.get_String(tgt_handles["etu"]))

            pre = _read()
            print(f"[INFO] #956 pre-state LexemeForm[etu]: {pre}")
            assert pre[0] == f"{TEST_PREFIX}old"

            tgt_project.LexEntry.ApplySyncableProperties(
                tgt_entry, {"LexemeForm": props["LexemeForm"]}, ws_map={"seh": "etu"}
            )
            post = _read()
            print(f"[INFO] #956 post-state LexemeForm[etu]: {post}")
            assert post == (f"{TEST_PREFIX}kuda", tgt_handles["etu"])
            readback = tgt_project.LexEntry.GetSyncableProperties(_concrete(tgt_project, tgt_entry))
            assert readback["LexemeForm"].get("etu") == f"{TEST_PREFIX}kuda"
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("LexSenseOperations", "modify")
    def test_957_single_strings_keep_their_writing_system(self, sena3_sandbox, target_sandbox):
        """#957: Source / ScientificName (sense), ImportResidue (entry) and
        Reference (example) set in Sena 3 'seh' arrive in Target 'etu' (via
        ws_map), not in Target's default analysis WS 'en'. ScientificName
        in 'en' stays 'en'."""
        from SIL.LCModel.Core.Text import TsStringUtils

        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_h, tgt_h = _ws_handles(src_project), _ws_handles(tgt_project)
        ws_map = {"seh": "etu"}

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}src957")
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}tgt957")
        src_sense, tgt_sense = _first_sense(src_entry), _first_sense(tgt_entry)
        src_ex = src_project.Examples.Create(src_sense, f"{TEST_PREFIX}ex")
        tgt_ex = tgt_project.Examples.Create(tgt_sense, f"{TEST_PREFIX}ex")
        try:
            with src_project.Senses._TransactionCM("test setup"):
                src_sense.Source = TsStringUtils.MakeString(f"{TEST_PREFIX}fonte", src_h["seh"])
                src_sense.ScientificName = TsStringUtils.MakeString(f"{TEST_PREFIX}sci", src_h["en"])
                src_entry.ImportResidue = TsStringUtils.MakeString(f"{TEST_PREFIX}res", src_h["seh"])
                src_ex.Reference = TsStringUtils.MakeString(f"{TEST_PREFIX}ref", src_h["seh"])

            sense_props = src_project.Senses.GetSyncableProperties(src_sense)
            entry_props = src_project.LexEntry.GetSyncableProperties(src_entry)
            ex_props = src_project.Examples.GetSyncableProperties(src_ex)
            print(
                f"\n[INFO] source props: Source={sense_props['Source']} "
                f"ScientificName={sense_props['ScientificName']} "
                f"ImportResidue={entry_props['ImportResidue']} Reference={ex_props['Reference']}"
            )
            assert sense_props["Source"] == {"seh": f"{TEST_PREFIX}fonte"}
            assert sense_props["ScientificName"] == {"en": f"{TEST_PREFIX}sci"}
            assert entry_props["ImportResidue"] == {"seh": f"{TEST_PREFIX}res"}
            assert ex_props["Reference"] == {"seh": f"{TEST_PREFIX}ref"}

            def _read():
                s = _concrete(tgt_project, tgt_sense)
                e = _concrete(tgt_project, tgt_entry)
                x = _concrete(tgt_project, tgt_ex)
                return {
                    "Source": _ts(s.Source),
                    "ScientificName": _ts(s.ScientificName),
                    "ImportResidue": _ts(e.ImportResidue),
                    "Reference": _ts(x.Reference),
                }

            pre = _read()
            print(f"[INFO] #957 pre-state (text, ws handle): {pre}")

            tgt_project.Senses.ApplySyncableProperties(
                tgt_sense,
                {"Source": sense_props["Source"], "ScientificName": sense_props["ScientificName"]},
                ws_map=ws_map,
            )
            tgt_project.LexEntry.ApplySyncableProperties(
                tgt_entry, {"ImportResidue": entry_props["ImportResidue"]}, ws_map=ws_map
            )
            tgt_project.Examples.ApplySyncableProperties(
                tgt_ex, {"Reference": ex_props["Reference"]}, ws_map=ws_map
            )

            post = _read()
            print(f"[INFO] #957 post-state (text, ws handle): {post}")
            print(f"[INFO] Target handles: etu={tgt_h['etu']} en={tgt_h['en']}")
            assert post["Source"] == (f"{TEST_PREFIX}fonte", tgt_h["etu"])
            assert post["ScientificName"] == (f"{TEST_PREFIX}sci", tgt_h["en"])
            assert post["ImportResidue"] == (f"{TEST_PREFIX}res", tgt_h["etu"])
            assert post["Reference"] == (f"{TEST_PREFIX}ref", tgt_h["etu"])

            readback = tgt_project.Senses.GetSyncableProperties(_concrete(tgt_project, tgt_sense))
            assert readback["Source"] == {"etu": f"{TEST_PREFIX}fonte"}
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)
