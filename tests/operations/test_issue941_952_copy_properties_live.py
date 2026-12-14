#
#   test_issue941_952_copy_properties_live.py
#
#   Class: TestCopyPropertiesApplySyncableLive
#          Live verification for issues #941 and #952:
#          - #941: MergeOperations.copy_properties copies every syncable
#            field through the target ops' ApplySyncableProperties, not
#            only the six in its old setter table (here: a sense's
#            DiscourseNote and EncyclopedicInfo, and an allomorph's
#            IsAbstract bool), honouring an optional ws_map.
#          - #952: an allomorph's MorphTypeRA (a GUID string in
#            GetSyncableProperties) is resolved to the TARGET project's
#            morph type and written, on both copy_properties and
#            create_object.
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
#     python -m pytest tests/operations/test_issue941_952_copy_properties_live.py \
#         -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon.sync.merge_ops import MergeOperations

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_941_"


def _ws_handles(project):
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _multistring_by_ws(project, multistring):
    """{ws_id: text} read straight from an LCM IMultiString."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    out = {}
    for ws_id, handle in _ws_handles(project).items():
        text = ITsString(multistring.get_String(handle)).Text
        if text:
            out[ws_id] = text
    return out


def _morph_type(project, tag_name):
    """The project's IMoMorphType for a MoMorphTypeTags GUID constant."""
    from SIL.LCModel import MoMorphTypeTags

    from flexicon.code.lcm_casting import cast_to_concrete

    return cast_to_concrete(project.Object(getattr(MoMorphTypeTags, tag_name)))


def _new_sense(project, label):
    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    for sense in entry.SensesOS:
        return entry, sense
    pytest.fail("LexEntry.Create(create_blank_sense=True) made no sense")


def _new_affix(project, label, tag_name):
    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    allomorph = project.Allomorphs.Create(entry, f"{TEST_PREFIX}{label}", _morph_type(project, tag_name))
    return entry, allomorph


class TestCopyPropertiesApplySyncableLive:
    @pytest.mark.live_phase("MergeOperations", "modify")
    def test_sense_fields_outside_old_setter_table_are_copied(self, sena3_sandbox, target_sandbox):
        """#941: via update_object with raw project.Object(guid) objects (as
        SyncEngine.sync passes them), DiscourseNote and EncyclopedicInfo
        reach the target sense, and ws_map sends a 'pt' alternative to
        Target's 'en'."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        assert "pt" not in _ws_handles(tgt_project)

        src_entry, src = _new_sense(src_project, "src_sense")
        tgt_entry, tgt = _new_sense(tgt_project, "tgt_sense")
        try:
            from SIL.LCModel.Core.Text import TsStringUtils

            with src_project.Senses._TransactionCM("test setup"):
                src.DiscourseNote.set_String(
                    src_handles["en"], TsStringUtils.MakeString(f"{TEST_PREFIX}topic", src_handles["en"])
                )
                src.EncyclopedicInfo.set_String(
                    src_handles["pt"], TsStringUtils.MakeString(f"{TEST_PREFIX}enciclopedia", src_handles["pt"])
                )

            pre = (_multistring_by_ws(tgt_project, tgt.DiscourseNote), _multistring_by_ws(tgt_project, tgt.EncyclopedicInfo))
            print(f"\n[INFO] sense pre-state (DiscourseNote, EncyclopedicInfo): {pre}")

            changed = MergeOperations(tgt_project).update_object(
                tgt_project.Object(str(tgt.Guid)),
                src_project.Object(str(src.Guid)),
                src_project.Senses,
                tgt_project.Senses,
                ws_map={"pt": "en"},
            )

            tgt = tgt_project.Object(str(tgt.Guid))
            from flexicon.code.lcm_casting import cast_to_concrete

            tgt = cast_to_concrete(tgt)
            post = (_multistring_by_ws(tgt_project, tgt.DiscourseNote), _multistring_by_ws(tgt_project, tgt.EncyclopedicInfo))
            print(f"[INFO] sense post-state (DiscourseNote, EncyclopedicInfo): {post}")
            assert changed is True
            assert post[0].get("en") == f"{TEST_PREFIX}topic"
            assert post[1].get("en") == f"{TEST_PREFIX}enciclopedia"
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("MergeOperations", "modify")
    def test_allomorph_morph_type_and_bool_are_copied(self, sena3_sandbox, target_sandbox):
        """#952 + #941: a suffix allomorph copied onto a prefix allomorph
        gets the suffix morph type (Target's own object) and IsAbstract."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        suffix_guid = str(_morph_type(tgt_project, "kguidMorphSuffix").Guid)

        src_entry, src = _new_affix(src_project, "src_allo", "kguidMorphSuffix")
        tgt_entry, tgt = _new_affix(tgt_project, "tgt_allo", "kguidMorphPrefix")
        try:
            src_project.Allomorphs.SetIsAbstract(src, True)

            pre = (str(tgt.MorphTypeRA.Guid), tgt.IsAbstract)
            print(f"\n[INFO] allomorph pre-state (MorphTypeRA, IsAbstract): {pre}")
            assert pre[0] != suffix_guid and pre[1] is False

            changed = MergeOperations(tgt_project).copy_properties(src, tgt, src_project.Allomorphs, tgt_project.Allomorphs)

            from flexicon.code.lcm_casting import cast_to_concrete

            tgt = cast_to_concrete(tgt_project.Object(str(tgt.Guid)))
            post = (str(tgt.MorphTypeRA.Guid), tgt.IsAbstract)
            print(f"[INFO] allomorph post-state (MorphTypeRA, IsAbstract): {post}")
            assert changed is True
            assert post == (suffix_guid, True)
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("MergeOperations", "add")
    def test_create_object_allomorph_gets_source_morph_type(self, sena3_sandbox, target_sandbox):
        """#952 on the create path: Create() is forced to make a PREFIX
        allomorph (create_kwargs), so only the property copy can give it the
        source's suffix morph type."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        suffix_guid = str(_morph_type(tgt_project, "kguidMorphSuffix").Guid)

        src_entry, src = _new_affix(src_project, "src_create", "kguidMorphSuffix")
        src_project.Allomorphs.SetForm(src, f"{TEST_PREFIX}ka", _ws_handles(src_project)["en"])
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}tgt_owner")
        try:
            pre_count = tgt_entry.AlternateFormsOS.Count
            print(f"\n[INFO] create pre-state: AlternateFormsOS.Count={pre_count}")

            created = MergeOperations(tgt_project).create_object(
                tgt_project.Allomorphs,
                src,
                src_project.Allomorphs,
                parent_obj=tgt_entry,
                morphType=_morph_type(tgt_project, "kguidMorphPrefix"),
            )

            from flexicon.code.lcm_casting import cast_to_concrete

            created = cast_to_concrete(tgt_project.Object(str(created.Guid)))
            post = (tgt_entry.AlternateFormsOS.Count, str(created.MorphTypeRA.Guid))
            print(f"[INFO] create post-state (AlternateFormsOS.Count, MorphTypeRA): {post}")
            assert post == (pre_count + 1, suffix_guid)
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)
