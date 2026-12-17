#
#   test_issue1046_1047_translation_guid_live.py
#
#   Live #1046 / #1047: importer merger remaps reach SyncEngine; merge
#   update does not attach a stale ops remap after a direct apply.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

from flexicon.sync import HierarchicalImporter
from flexicon.sync.engine import SyncEngine, SyncResult
from flexicon.sync.merge_ops import MergeOperations

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0981046-0000-4000-8000-000000000001"
G_CLASH = "a0981046-0000-4000-8000-000000000002"
G_OTHER = "a0981046-0000-4000-8000-000000000003"


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


def _translation_guids(example):
    from SIL.LCModel import ICmTranslation

    return [str(ICmTranslation(trans).Guid) for trans in example.TranslationsOC]


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_importer_merger_remap_reaches_sync_engine_lcm_readback(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id = next(
            w.Id
            for w in project.WritingSystems.GetAll()
            if w.Handle == project.project.DefaultAnalWs
        )
        type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)

        entry = project.LexEntry.Create("TEST_1046_entry")
        ex_owner = ops.Create(entry.SensesOS[0], "TEST_1046_owner")
        ex_target = ops.Create(entry.SensesOS[0], "TEST_1046_target")

        pre_owner_guids = _translation_guids(ex_owner)
        pre_target_guids = _translation_guids(ex_target)
        print("\n#1046 pre-owner TranslationsOC guids:", pre_owner_guids)
        print("#1046 pre-target TranslationsOC guids:", pre_target_guids)

        ops.ApplySyncableProperties(
            ex_owner, {"TranslationsOC": [_row(G_OWNER, "owned", type_guid, ws_id)]}
        )
        owner_guids_after = _translation_guids(ex_owner)
        print("#1046 post-owner-apply guids:", owner_guids_after)
        assert G_OWNER in owner_guids_after

        engine = SyncEngine(project, project)
        importer = HierarchicalImporter(project, project, sync_engine=engine)
        props = ops.GetSyncableProperties(ex_target)
        props["TranslationsOC"] = [
            _row(G_OWNER, "clash attempt", type_guid, ws_id),
            _row(G_OTHER, "fresh", type_guid, ws_id),
        ]
        importer.merger._apply_syncable(props, ex_target, ops, None)
        result = SyncResult("LexExampleSentence")
        importer._finalize_translation_guid_replacements(result)

        remap_on_ops = dict(ops.GetLastTranslationGuidReplacements())
        assert remap_on_ops == {}
        assigned = engine.translation_guid_replacements[G_OWNER.lower()]
        post_target_guids = _translation_guids(ex_target)
        print("#1046 post-importer-merger engine remap:", engine.translation_guid_replacements)
        print("#1046 post-importer-merger target guids:", post_target_guids)
        assert assigned in post_target_guids
        assert G_OWNER not in post_target_guids
        assert project.Object(assigned).Owner.Hvo == ex_target.Hvo
        assert project.Object(G_OWNER).Owner.Hvo == ex_owner.Hvo
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_merge_update_skips_stale_remap_after_direct_apply(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id = next(
            w.Id
            for w in project.WritingSystems.GetAll()
            if w.Handle == project.project.DefaultAnalWs
        )
        type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)

        entry = project.LexEntry.Create("TEST_1047_entry")
        ex_a = ops.Create(entry.SensesOS[0], "TEST_1047_a")
        ex_b = ops.Create(entry.SensesOS[0], "TEST_1047_b")

        ops.ApplySyncableProperties(
            ex_a, {"TranslationsOC": [_row(G_OWNER, "owned on a", type_guid, ws_id)]}
        )
        ops.ApplySyncableProperties(
            ex_b,
            {
                "TranslationsOC": [
                    _row(G_OWNER, "clash on b", type_guid, ws_id),
                    _row(G_CLASH, "fresh on b", type_guid, ws_id),
                ]
            },
        )
        stale_on_ops = dict(ops.GetLastTranslationGuidReplacements())
        print("\n#1047 stale remap on ops after direct apply:", stale_on_ops)
        assert G_OWNER.lower() in stale_on_ops

        merger = MergeOperations(project)
        pre_last = dict(merger.GetLastUpdateTranslationGuidReplacements())
        print("#1047 merger last-update before skipped update:", pre_last)

        changed = merger.update_object(ex_b, ex_b, ops, ops)
        post_last = dict(merger.GetLastUpdateTranslationGuidReplacements())
        post_ops = dict(ops.GetLastTranslationGuidReplacements())
        print("#1047 merger update changed:", changed)
        print("#1047 merger last-update after skipped update:", post_last)
        print("#1047 ops remap after skipped update:", post_ops)

        assert not changed
        assert post_last == {}
        assert post_ops == {}
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)
