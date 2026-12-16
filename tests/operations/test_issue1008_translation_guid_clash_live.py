#
#   test_issue1008_translation_guid_clash_live.py
#
#   Live #1008: translation GUID already owned elsewhere is regenerated on
#   create rows; update-in-place by owned GUID is unchanged.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0986008-0000-4000-8000-000000000001"
G_CLASH = "a0986008-0000-4000-8000-000000000002"
G_NEW = "a0986008-0000-4000-8000-000000000003"


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


def _translation_guids(project, example):
    from SIL.LCModel import ICmTranslation

    out = []
    for trans in example.TranslationsOC:
        concrete = ICmTranslation(trans)
        out.append(str(concrete.Guid))
    return out


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_create_row_regenerates_guid_when_already_in_project(target_sandbox):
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

        entry = project.LexEntry.Create("TEST_1008_entry")
        ex_owner = ops.Create(entry.SensesOS[0], "TEST_1008_owner")
        ex_target = ops.Create(entry.SensesOS[0], "TEST_1008_target")

        ops.ApplySyncableProperties(
            ex_owner, {"TranslationsOC": [_row(G_OWNER, "owned", type_guid, ws_id)]}
        )
        assert G_OWNER in _translation_guids(project, ex_owner)

        ops.ApplySyncableProperties(
            ex_target,
            {
                "TranslationsOC": [
                    _row(G_OWNER, "stolen attempt", type_guid, ws_id),
                    _row(G_NEW, "fresh", type_guid, ws_id),
                ]
            },
        )
        target_guids = _translation_guids(project, ex_target)
        assert G_NEW in target_guids
        assert G_OWNER not in target_guids
        assert len(target_guids) == 2
        assert project.Object(G_OWNER).Owner.Hvo == ex_owner.Hvo
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)