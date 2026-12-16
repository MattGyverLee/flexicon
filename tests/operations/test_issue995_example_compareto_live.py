#
#   test_issue995_example_compareto_live.py
#
#   Live read-path check: CompareTo flags translation GUID-only drift (#995).
#
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue995_example_compareto_live.py -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G1 = "a0985995-0000-4000-8000-000000000001"
G2 = "a0985995-0000-4000-8000-000000000002"


def _read_translations(project, example):
    from SIL.LCModel import ILexExampleSentence

    fresh = ILexExampleSentence(project.Object(example.Hvo))
    ws = project.project.DefaultAnalWs
    return {
        str(t.Guid): (
            t.Translation.get_String(ws).Text,
            None if t.TypeRA is None else str(t.TypeRA.Guid),
        )
        for t in fresh.TranslationsOC
    }


def test_compareto_flags_translation_guid_only_difference(target_sandbox):
    project = target_sandbox
    ops = project.Examples
    ws_id = next(
        w.Id for w in project.WritingSystems.GetAll()
        if w.Handle == project.project.DefaultAnalWs
    )
    type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)
    text = "TEST_995_compare"

    entry = project.LexEntry.Create("TEST_995_entry")
    try:
        ex_a = ops.Create(entry.SensesOS[0], "TEST_995_a")
        ex_b = ops.Create(entry.SensesOS[0], "TEST_995_b")
        row = lambda guid: {
            "Guid": guid,
            "Translation": {ws_id: text},
            "TypeRA": type_guid,
        }
        ops.ApplySyncableProperties(ex_a, {"TranslationsOC": [row(G1)]})
        ops.ApplySyncableProperties(ex_b, {"TranslationsOC": [row(G2)]})

        pre_a = _read_translations(project, ex_a)
        pre_b = _read_translations(project, ex_b)
        print("\n#995 pre-state ex_a:", pre_a)
        print("#995 pre-state ex_b:", pre_b)

        is_diff, differences = ops.CompareTo(ex_a, ex_b)
        print("#995 CompareTo:", is_diff, differences)

        assert is_diff is True
        assert differences.guid_only_keys == ("TranslationsOC",)
        assert "__guid_only_keys__" not in differences
        assert differences["TranslationsOC"][0][0]["Guid"] == G1
        assert differences["TranslationsOC"][1][0]["Guid"] == G2
    finally:
        project.LexEntry.Delete(entry)