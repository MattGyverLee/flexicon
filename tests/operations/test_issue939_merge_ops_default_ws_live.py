#
#   test_issue939_merge_ops_default_ws_live.py
#
#   Class: TestMergeOpsDefaultWsPathsLive
#          Live verification for issue #939 (duplicate of #928): the
#          MergeOperations paths that copied only the default writing
#          system -- update_object(fields=[...]) / _update_field, and
#          create_object's create-time text -- must write each writing-system
#          alternative to its own writing system in the target.
#
#   Projects: sena3_sandbox and target_sandbox ONLY (fresh tempdir copies of
#   the .fwbackup fixtures) -- never the in-place Sena 3 or Target.
#
#   Live inventory (from the #891 live test, 2026-12-10):
#     Sena 3: en, pt, seh, seh-fonipa-x-etic; default analysis 'pt',
#             default vernacular 'seh'.
#     Target: en, etu; default analysis 'en', default vernacular 'etu'.
#   The only shared writing system is 'en', so every test is built so
#   that the pre-fix behaviour (source default -> target default) puts a
#   detectable source text into the wrong Target slot.
#
#   Invocation (never bare `pytest` -- see tests/LIVE_TESTING.md):
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue939_merge_ops_default_ws_live.py \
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

TEST_PREFIX = "TEST_939_"


def _ws_handles(project):
    """{ws_id: handle} for the project's active writing systems."""
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _gloss_by_ws(project, sense):
    return {ws_id: project.Senses.GetGloss(sense, h) for ws_id, h in _ws_handles(project).items()}


def _lexeme_form_by_ws(project, entry):
    return {ws_id: project.LexEntry.GetLexemeForm(entry, h) for ws_id, h in _ws_handles(project).items()}


def _raw_lexeme_form(entry, handle):
    """The stored lexeme-form text, without the getter's *** normalization."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    return ITsString(entry.LexemeFormOA.Form.get_String(handle)).Text


def _source_sense(project):
    for entry in project.LexiconAllEntries():
        for sense in entry.SensesOS:
            return sense
    pytest.fail("Source project has no senses")


def _new_target_sense(project, label):
    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    for sense in entry.SensesOS:
        return entry, sense
    pytest.fail("LexEntry.Create(create_blank_sense=True) made no sense")


class TestMergeOpsDefaultWsPathsLive:
    @pytest.mark.live_phase("MergeOperations", "modify")
    def test_update_object_fields_gloss_keeps_languages_apart(self, sena3_sandbox, target_sandbox):
        """Sena 3 -> Target via update_object(fields=["gloss"]): Target's
        English gloss gets the English text, never Sena 3's default-WS
        Portuguese text (the exact case in #939)."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        assert src_project.WritingSystems.GetDefaultAnalysis().Id != tgt_project.WritingSystems.GetDefaultAnalysis().Id

        src = _source_sense(src_project)
        src_project.Senses.SetGloss(src, f"{TEST_PREFIX}house", src_handles["en"])
        src_project.Senses.SetGloss(src, f"{TEST_PREFIX}casa", src_handles["pt"])

        entry, tgt = _new_target_sense(tgt_project, "update_field")
        try:
            pre = _gloss_by_ws(tgt_project, tgt)
            print(f"\n[INFO] test1 target pre-state: {pre}")

            changed = MergeOperations(tgt_project).update_object(
                tgt, src, src_project.Senses, tgt_project.Senses, fields=["gloss"]
            )

            post = _gloss_by_ws(tgt_project, tgt)
            print(f"[INFO] test1 target post-state: {post}")
            assert changed is True
            assert post["en"] == f"{TEST_PREFIX}house"
            assert f"{TEST_PREFIX}casa" not in post.values()
        finally:
            tgt_project.LexEntry.Delete(entry)

    @pytest.mark.live_phase("MergeOperations", "add")
    def test_create_object_lexentry_uses_matching_writing_system(self, sena3_sandbox, target_sandbox):
        """Sena 3 -> Target via create_object: the source lexeme form has a
        'seh' (Sena 3 default vernacular) and an 'en' alternative. Target
        lacks 'seh', so the entry is created in Target's 'en' slot and
        Target's default vernacular ('etu') gets no Sena text -- pre-fix,
        the 'seh' text landed in 'etu'."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        tgt_handles = _ws_handles(tgt_project)
        assert "seh" not in tgt_handles and "en" in tgt_handles

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}nyumba", wsHandle=src_handles["seh"])
        src_project.LexEntry.SetLexemeForm(src_entry, f"{TEST_PREFIX}house", src_handles["en"])
        created = None
        try:
            print(f"\n[INFO] test2 source lexeme form: {_lexeme_form_by_ws(src_project, src_entry)}")

            created = MergeOperations(tgt_project).create_object(tgt_project.LexEntry, src_entry, src_project.LexEntry)

            post = _lexeme_form_by_ws(tgt_project, created)
            print(f"[INFO] test2 target post-state (re-read from LCM): {post}")
            assert post["en"] == f"{TEST_PREFIX}house"
            assert f"{TEST_PREFIX}nyumba" not in post.values()
        finally:
            if created is not None:
                tgt_project.LexEntry.Delete(created)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("MergeOperations", "add")
    def test_create_object_no_shared_writing_system_not_needed_is_skipped(self, sena3_sandbox, target_sandbox):
        """A lexeme form only in 'seh' fits no Target writing system and
        nothing relies on the entry: create_object returns None (no raise)
        and Target gains no entry."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}only_seh", wsHandle=src_handles["seh"])
        before = sum(1 for _ in tgt_project.LexiconAllEntries())
        try:
            created = MergeOperations(tgt_project).create_object(tgt_project.LexEntry, src_entry, src_project.LexEntry)
            after = sum(1 for _ in tgt_project.LexiconAllEntries())
            print(f"\n[INFO] test3 create_object returned {created!r}; target entry count: {before} -> {after}")
            assert created is None
            assert after == before
        finally:
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("MergeOperations", "add")
    def test_create_object_no_shared_writing_system_needed_gets_placeholder(self, sena3_sandbox, target_sandbox):
        """Same 'seh'-only entry, but needed_by_others=True: it is created
        with FLEx's *** placeholder in Target's default vernacular slot
        ('etu'), and the Sena text is nowhere in Target (the #950 report)."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        tgt_handles = _ws_handles(tgt_project)
        default_vern = tgt_project.WritingSystems.GetDefaultVernacular().Id

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}needed_seh", wsHandle=src_handles["seh"])
        created = None
        try:
            created = MergeOperations(tgt_project).create_object(
                tgt_project.LexEntry, src_entry, src_project.LexEntry, needed_by_others=True
            )
            assert created is not None
            raw = {ws_id: _raw_lexeme_form(created, h) for ws_id, h in tgt_handles.items()}
            print(f"\n[INFO] test4 target default vernacular: {default_vern}")
            print(f"[INFO] test4 target raw lexeme form (re-read from LCM): {raw}")
            assert raw[default_vern] == "***"
            assert f"{TEST_PREFIX}needed_seh" not in raw.values()
        finally:
            if created is not None:
                tgt_project.LexEntry.Delete(created)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("MergeOperations", "add")
    def test_create_object_etymology_form_and_gloss_per_writing_system(self, sena3_sandbox, target_sandbox):
        """Etymology Form/Gloss are no longer passed to Create() (default
        WS); they are copied per writing system afterwards. Sena 3 'en'
        lands in Target 'en'; Sena 3 'pt' (absent from Target) is dropped,
        never written into Target's 'en'."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_handles = _ws_handles(src_project)
        tgt_handles = _ws_handles(tgt_project)

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}ety_src")
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}ety_tgt")
        try:
            src_ety = src_project.Etymology.Create(src_entry)
            src_project.Etymology.SetForm(src_ety, f"{TEST_PREFIX}telephone", src_handles["en"])
            src_project.Etymology.SetForm(src_ety, f"{TEST_PREFIX}telefone", src_handles["pt"])
            src_project.Etymology.SetGloss(src_ety, f"{TEST_PREFIX}far voice", src_handles["en"])
            src_project.Etymology.SetGloss(src_ety, f"{TEST_PREFIX}voz distante", src_handles["pt"])

            created = MergeOperations(tgt_project).create_object(
                tgt_project.Etymology, src_ety, src_project.Etymology, parent_obj=tgt_entry
            )

            form = {ws_id: tgt_project.Etymology.GetForm(created, h) for ws_id, h in tgt_handles.items()}
            gloss = {ws_id: tgt_project.Etymology.GetGloss(created, h) for ws_id, h in tgt_handles.items()}
            print(f"\n[INFO] test5 target etymology form (re-read from LCM): {form}")
            print(f"[INFO] test5 target etymology gloss (re-read from LCM): {gloss}")
            assert form["en"] == f"{TEST_PREFIX}telephone"
            assert gloss["en"] == f"{TEST_PREFIX}far voice"
            assert f"{TEST_PREFIX}telefone" not in form.values()
            assert f"{TEST_PREFIX}voz distante" not in gloss.values()
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)
