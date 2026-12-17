#
#   test_issue1012_translation_guid_replacement_live.py
#
#   Live #1012: translation GUID clash reports payload->assigned remap and
#   LCM readback matches the mapping.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0986012-0000-4000-8000-000000000001"
G_CLASH = "a0986012-0000-4000-8000-000000000002"
G_OTHER = "a0986012-0000-4000-8000-000000000003"


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


def _translation_guids(project, example):
    from SIL.LCModel import ICmTranslation

    return [str(ICmTranslation(trans).Guid) for trans in example.TranslationsOC]


def _translation_texts(project, example, ws_handle):
    from SIL.LCModel import ICmTranslation

    texts = []
    for trans in example.TranslationsOC:
        icm = ICmTranslation(trans)
        ts = icm.Translation.get_String(ws_handle)
        texts.append(ts.Text if ts is not None else "")
    return texts


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_replacement_mapping_matches_lcm_readback(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        from SIL.LCModel import ICmTranslation

        ops = project.Examples
        ws_id = next(
            w.Id
            for w in project.WritingSystems.GetAll()
            if w.Handle == project.project.DefaultAnalWs
        )
        ws_handle = project.project.DefaultAnalWs
        type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)

        entry = project.LexEntry.Create("TEST_1012_entry")
        ex_owner = ops.Create(entry.SensesOS[0], "TEST_1012_owner")
        ex_target = ops.Create(entry.SensesOS[0], "TEST_1012_target")

        ops.ApplySyncableProperties(
            ex_owner, {"TranslationsOC": [_row(G_OWNER, "owned", type_guid, ws_id)]}
        )

        assert _translation_guids(project, ex_target) == []
        assert G_OWNER in _translation_guids(project, ex_owner)
        owner_hvo_before = ex_owner.Hvo
        assert project.Object(G_OWNER).Owner.Hvo == owner_hvo_before

        ops.ApplySyncableProperties(
            ex_target,
            {
                "TranslationsOC": [
                    _row(G_OWNER, "stolen attempt", type_guid, ws_id),
                    _row(G_OTHER, "fresh", type_guid, ws_id),
                ]
            },
        )

        remap = ops.GetLastTranslationGuidReplacements()
        assert G_OWNER.lower() in remap
        assigned = remap[G_OWNER.lower()]
        target_guids = _translation_guids(project, ex_target)
        assert assigned in target_guids
        assert G_OWNER not in target_guids
        assert G_OTHER in target_guids
        assert len(remap) == 1

        target_texts = _translation_texts(project, ex_target, ws_handle)
        assert "stolen attempt" in target_texts
        assert "fresh" in target_texts

        assigned_obj = project.Object(assigned)
        assert ICmTranslation(assigned_obj).Owner.Hvo == ex_target.Hvo
        assert project.Object(G_OWNER).Owner.Hvo == owner_hvo_before
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)