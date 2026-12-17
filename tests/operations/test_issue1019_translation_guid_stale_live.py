#
#   test_issue1019_translation_guid_stale_live.py
#
#   Live #1019: translation Guid remap on project.Examples must not leak across
#   ApplySyncableProperties calls on different examples (target_sandbox ONLY).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G_OWNER = "a0986019-0000-4000-8000-000000000001"
G_CLASH = "a0986019-0000-4000-8000-000000000002"
G_FRESH = "a0986019-0000-4000-8000-000000000003"


def _row(guid, text, type_guid, ws_id):
    return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_guid}


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_remap_cleared_after_second_apply_on_different_example(target_sandbox):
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

        entry = project.LexEntry.Create("TEST_1019_entry")
        ex_a = ops.Create(entry.SensesOS[0], "TEST_1019_a")
        ex_b = ops.Create(entry.SensesOS[0], "TEST_1019_b")

        # First apply: GUID clash produces a non-empty remap on the shared ops instance.
        ops.ApplySyncableProperties(
            ex_a, {"TranslationsOC": [_row(G_OWNER, "owned on a", type_guid, ws_id)]}
        )
        ops.ApplySyncableProperties(
            ex_b,
            {
                "TranslationsOC": [
                    _row(G_OWNER, "clash on b", type_guid, ws_id),
                    _row(G_FRESH, "fresh on b", type_guid, ws_id),
                ]
            },
        )
        remap_after_clash = dict(ops.GetLastTranslationGuidReplacements())
        assert G_OWNER.lower() in remap_after_clash
        print("\n#1019 after clash apply remap:", remap_after_clash)

        # Second apply on another example with no clash: remap must be empty.
        ex_c = ops.Create(entry.SensesOS[0], "TEST_1019_c")
        ops.ApplySyncableProperties(
            ex_c, {"TranslationsOC": [_row(G_CLASH, "only on c", type_guid, ws_id)]}
        )
        remap_after_clean = ops.GetLastTranslationGuidReplacements()
        print("#1019 after no-clash apply remap:", remap_after_clean)
        assert remap_after_clean == {}
        assert project.Object(G_CLASH).Owner.Hvo == ex_c.Hvo
    finally:
        if entry is not None:
            project.LexEntry.Delete(entry)
