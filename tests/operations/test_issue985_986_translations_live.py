#
#   test_issue985_986_translations_live.py
#
#   Live check of example translations through Get/ApplySyncableProperties
#   (#985 GUID kept, #986 no silent text loss). target_sandbox ONLY: a tempdir
#   restore of the Target .fwbackup, never a real project.
#
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue985_986_translations_live.py -m requires_live_project -q -s
#
#   #996 adds test_translation_guid_and_untyped_text_persists_after_save_and_reopen
#   (target_sandbox_path: same Target .fwbackup sandbox, test-owned lifecycle).
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G1 = "a0985986-0000-4000-8000-000000000001"
G2 = "a0985986-0000-4000-8000-000000000002"
G3 = "a0985986-0000-4000-8000-000000000003"
UNKNOWN_TYPE = "a0985986-0000-4000-8000-0000000000ff"


def _read(project, example):
    """The example's translations, re-read from the LCM by HVO:
    {guid: (hvo, text, type guid)}."""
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


def test_translation_guid_and_untyped_text(target_sandbox):
    from flexicon.code.FLExProject import FP_ParameterError

    project = target_sandbox
    ops = project.Examples
    ws_id = next(
        w.Id for w in project.WritingSystems.GetAll()
        if w.Handle == project.project.DefaultAnalWs
    )
    type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)

    def row(guid, text, type_=type_guid):
        return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_}

    def apply(example, *rows):
        ops.ApplySyncableProperties(example, {"TranslationsOC": list(rows)})

    entry = project.LexEntry.Create("TEST_985_entry")
    try:
        ex1 = ops.Create(entry.SensesOS[0], "TEST_985_one")
        ex2 = ops.Create(entry.SensesOS[0], "TEST_985_two")
        print("\npre-state:", _read(project, ex1))
        assert _read(project, ex1) == {}

        # GUIDs kept (#985); untyped text kept, still untyped (#986).
        apply(ex1, row(G1, "typed"), row(G2, "untyped", None))
        first = _read(project, ex1)
        print("after apply:", first)
        assert {g: v[1:] for g, v in first.items()} == {
            G1: ("typed", type_guid), G2: ("untyped", None)}
        assert project.Object(G1).Owner.Hvo == ex1.Hvo
        assert project.Object(G1).ClassName == "CmTranslation"

        # Re-applying the example's own payload keeps the same objects.
        ops.ApplySyncableProperties(ex1, ops.GetSyncableProperties(ex1))
        print("after re-apply:", _read(project, ex1))
        assert _read(project, ex1) == first

        # A GUID owned by another example: create row gets a fresh identity (#1008).
        apply(ex2, row(G3, "mine"))
        second = _read(project, ex2)
        clash_new = "a0985986-0000-4000-8000-000000000004"
        apply(ex2, row(clash_new, "new"), row(G1, "stolen"))
        after_clash = _read(project, ex2)
        print("GUID clash regenerated:", after_clash)
        assert clash_new in after_clash
        assert G1 not in after_clash
        assert len(after_clash) == 2
        assert _read(project, ex1) == first
        assert project.Object(G1).Owner.Hvo == ex1.Hvo

        # A type the target lacks: keep text untyped (#994); strict still raises.
        apply(
            ex1,
            row(G1, "retyped?", UNKNOWN_TYPE),
            row(G2, first[G2][1], None),
        )
        retyped = _read(project, ex1)
        print("unknown type (non-strict):", retyped)
        assert retyped[G1][1:] == ("retyped?", None)
        assert retyped[G2] == first[G2]

        with pytest.raises(FP_ParameterError) as excinfo:
            ops.ApplySyncableProperties(
                ex1,
                {
                    "TranslationsOC": [
                        row(G1, "lost?", UNKNOWN_TYPE),
                    ]
                },
                strict_translation_types=True,
            )
        print("unknown type (strict):", excinfo.value)
        assert _read(project, ex1) == retyped

        # Update in place, clear an absent alternative, remove the rest.
        apply(ex1, {"Guid": G1, "Translation": {}, "TypeRA": None})
        final = _read(project, ex1)
        print("after update:", final)
        assert final == {G1: (first[G1][0], None, None)}
        with pytest.raises(FP_ParameterError):
            project.Object(G2)
    finally:
        project.LexEntry.Delete(entry)


@pytest.mark.live_phase("LexExampleSentenceOperations", "modify")
def test_translation_guid_and_untyped_text_persists_after_save_and_reopen(
    target_sandbox_path,
):
    """#996: GUID, type, and untyped text survive CloseProject and reopen."""
    from SIL.LCModel import ILexExampleSentence

    from flexicon.code.FLExProject import FLExProject

    path = str(target_sandbox_path)
    project = FLExProject()
    project.OpenProject(path, writeEnabled=True, undoable=False)
    example_guid = None
    entry_guid = None
    try:
        ops = project.Examples
        ws_id = next(
            w.Id
            for w in project.WritingSystems.GetAll()
            if w.Handle == project.project.DefaultAnalWs
        )
        type_guid = str(list(project.lp.TranslationTagsOA.PossibilitiesOS)[0].Guid)

        def row(guid, text, type_=type_guid):
            return {"Guid": guid, "Translation": {ws_id: text}, "TypeRA": type_}

        entry = project.LexEntry.Create("TEST_996_entry")
        entry_guid = str(entry.Guid)
        ex = ops.Create(entry.SensesOS[0], "TEST_996_ex")
        example_guid = str(ex.Guid)

        ops.ApplySyncableProperties(
            ex,
            {"TranslationsOC": [row(G1, "typed"), row(G2, "untyped", None)]},
        )
        before_close = _read(project, ex)
        assert {g: v[1:] for g, v in before_close.items()} == {
            G1: ("typed", type_guid),
            G2: ("untyped", None),
        }
        print("\n#996 pre-close:", before_close)
    finally:
        project.CloseProject()

    reopened = FLExProject()
    reopened.OpenProject(path, writeEnabled=False)
    try:
        entry = reopened.Object(entry_guid)
        assert entry is not None
        ex = ILexExampleSentence(reopened.Object(example_guid))
        after_reopen = _read(reopened, ex)
        print("#996 after reopen:", after_reopen)
        assert {g: v[1:] for g, v in after_reopen.items()} == {
            G1: ("typed", type_guid),
            G2: ("untyped", None),
        }
        assert reopened.Object(G1).Owner.Hvo == ex.Hvo
    finally:
        reopened.CloseProject()

    # Cleanup in a third session so the tempdir teardown stays tidy.
    cleanup = FLExProject()
    cleanup.OpenProject(path, writeEnabled=True, undoable=False)
    try:
        cleanup.LexEntry.Delete(cleanup.Object(entry_guid))
    finally:
        cleanup.CloseProject()
