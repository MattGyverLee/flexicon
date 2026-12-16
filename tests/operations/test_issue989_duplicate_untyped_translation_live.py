#
#   test_issue989_duplicate_untyped_translation_live.py
#
#   ExampleOperations.Duplicate(deep=True) keeps untyped translation text
#   (#989). target_sandbox ONLY.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

G_UNTYPED = "a0985989-0000-4000-8000-000000000001"


def test_deep_duplicate_copies_untyped_translation(target_sandbox):
    project = target_sandbox
    ops = project.Examples
    ws_id = next(
        w.Id for w in project.WritingSystems.GetAll()
        if w.Handle == project.project.DefaultAnalWs
    )
    entry = project.LexEntry.Create("TEST_989_entry")
    try:
        example = ops.Create(entry.SensesOS[0], "TEST_989_vern")
        ops.ApplySyncableProperties(
            example,
            {
                "TranslationsOC": [
                    {
                        "Guid": G_UNTYPED,
                        "Translation": {ws_id: "TEST_989_gloss"},
                        "TypeRA": None,
                    }
                ]
            },
        )
        from SIL.LCModel import ILexExampleSentence

        before = ILexExampleSentence(project.Object(example.Hvo))
        src_trans = list(before.TranslationsOC)
        assert len(src_trans) == 1
        assert src_trans[0].TypeRA is None

        dup = ops.Duplicate(example, deep=True)
        fresh_dup = ILexExampleSentence(project.Object(dup.Hvo))
        trans = list(fresh_dup.TranslationsOC)
        print("\n#989 duplicate: source_trans=%d dup_trans=%d type=%r text=%r" % (
            len(list(before.TranslationsOC)),
            len(trans),
            None if not trans or trans[0].TypeRA is None else str(trans[0].TypeRA.Guid),
            trans[0].Translation.get_String(project.project.DefaultAnalWs).Text if trans else None,
        ))
        assert len(trans) == 1
        assert trans[0].TypeRA is None
        assert trans[0].Translation.get_String(project.project.DefaultAnalWs).Text == "TEST_989_gloss"
    finally:
        project.LexEntry.Delete(entry)