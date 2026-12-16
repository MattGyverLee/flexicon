#
#   test_issue1008_translation_guid_clash_live.py
#
#   Live #1008 / #1013: translation GUID planning on ApplySyncableProperties
#   (project clash, duplicate-in-payload, malformed GUID, owned-GUID update).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0986008-0000-4000-8000-000000000001"
G_NEW = "a0986008-0000-4000-8000-000000000003"

G_KEEP = "a0986013-0000-4000-8000-000000000001"
G_DUP_A = "a0986013-0000-4000-8000-000000000002"
G_DUP_B = "a0986013-0000-4000-8000-000000000003"


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


def _read(project, example):
    """Re-query the example and its translations from the LCM by HVO."""
    from SIL.LCModel import ILexExampleSentence

    fresh = ILexExampleSentence(project.Object(example.Hvo))
    ws = project.project.DefaultAnalWs
    return {
        str(t.Guid): (
            t.Hvo,
            t.Translation.get_String(ws).Text,
            None if t.TypeRA is None else str(t.TypeRA.Guid),
        )
        for t in fresh.TranslationsOC
    }


def _translation_guids(project, example):
    from SIL.LCModel import ICmTranslation

    out = []
    for trans in example.TranslationsOC:
        concrete = ICmTranslation(trans)
        out.append(str(concrete.Guid))
    return out


def _sandbox_ws_and_type(project):
    ws_id = next(
        w.Id
        for w in project.WritingSystems.GetAll()
        if w.Handle == project.project.DefaultAnalWs
    )
    type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)
    return ws_id, type_guid


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_create_row_regenerates_guid_when_already_in_project(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id, type_guid = _sandbox_ws_and_type(project)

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


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_duplicate_guids_in_payload_regenerate_on_create_rows(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id, type_guid = _sandbox_ws_and_type(project)

        entry = project.LexEntry.Create("TEST_1013_dup_entry")
        ex = ops.Create(entry.SensesOS[0], "TEST_1013_dup_ex")
        ops.ApplySyncableProperties(
            ex,
            {"TranslationsOC": [_row(G_KEEP, "seed", type_guid, ws_id)]},
        )
        keep_hvo = _read(project, ex)[G_KEEP][0]
        pre = _read(project, ex)
        assert pre == {G_KEEP: (keep_hvo, "seed", type_guid)}

        ops.ApplySyncableProperties(
            ex,
            {
                "TranslationsOC": [
                    _row(G_DUP_A, "first dup", type_guid, ws_id),
                    _row(G_DUP_A.upper(), "second dup", type_guid, ws_id),
                ]
            },
        )
        post = _read(project, ex)
        assert len(post) == 2
        assert G_KEEP not in post
        assert G_DUP_A in post
        assert post[G_DUP_A][1:] == ("first dup", type_guid)
        regen_keys = [g for g in post if g != G_DUP_A]
        assert len(regen_keys) == 1
        regen_guid = regen_keys[0]
        assert regen_guid.lower() != G_DUP_A.lower()
        assert post[regen_guid][1:] == ("second dup", type_guid)
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_malformed_guid_regenerates_on_create_row(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id, type_guid = _sandbox_ws_and_type(project)

        entry = project.LexEntry.Create("TEST_1013_bad_entry")
        ex = ops.Create(entry.SensesOS[0], "TEST_1013_bad_ex")
        ops.ApplySyncableProperties(
            ex,
            {"TranslationsOC": [_row(G_KEEP, "keep", type_guid, ws_id)]},
        )
        keep_hvo = _read(project, ex)[G_KEEP][0]

        ops.ApplySyncableProperties(
            ex,
            {
                "TranslationsOC": [
                    _row(G_KEEP, "updated", type_guid, ws_id),
                    _row("not-a-guid", "bad row", type_guid, ws_id),
                ]
            },
        )
        post = _read(project, ex)
        assert len(post) == 2
        assert G_KEEP in post
        assert post[G_KEEP][0] == keep_hvo
        assert post[G_KEEP][1:] == ("updated", type_guid)
        bad_keys = [g for g in post if g != G_KEEP]
        assert len(bad_keys) == 1
        bad_guid = bad_keys[0]
        assert bad_guid != "not-a-guid"
        assert post[bad_guid][1:] == ("bad row", type_guid)
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_owned_guid_updates_in_place_not_clash(target_sandbox):
    project = target_sandbox
    entry = None
    try:
        ops = project.Examples
        ws_id, type_guid = _sandbox_ws_and_type(project)

        entry = project.LexEntry.Create("TEST_1013_upd_entry")
        ex = ops.Create(entry.SensesOS[0], "TEST_1013_upd_ex")
        ops.ApplySyncableProperties(
            ex,
            {
                "TranslationsOC": [
                    _row(G_KEEP, "before", type_guid, ws_id),
                    _row(G_DUP_B, "other", type_guid, ws_id),
                ]
            },
        )
        pre = _read(project, ex)
        keep_hvo = pre[G_KEEP][0]
        assert len(pre) == 2

        ops.ApplySyncableProperties(
            ex,
            {
                "TranslationsOC": [
                    _row(G_KEEP.upper(), "after", type_guid, ws_id),
                ]
            },
        )
        post = _read(project, ex)
        assert len(post) == 1
        assert G_KEEP in post
        assert post[G_KEEP][0] == keep_hvo
        assert post[G_KEEP][1:] == ("after", type_guid)
        assert G_DUP_B not in post
        from flexicon.code.FLExProject import FP_ParameterError

        with pytest.raises(FP_ParameterError):
            project.Object(G_DUP_B)
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)