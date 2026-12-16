#
#   test_issue988_translation_create_live.py
#
#   SetTranslation must call ICmTranslationFactory.Create(owner, type) (#988).
#   target_sandbox ONLY.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_set_translation_creates_owned_translation(target_sandbox):
    project = target_sandbox
    ops = project.Examples
    entry = project.LexEntry.Create("TEST_988_entry")
    try:
        example = ops.Create(entry.SensesOS[0], "TEST_988_vern")
        assert list(example.TranslationsOC) == []

        ops.SetTranslation(example, "TEST_988_gloss")
        from SIL.LCModel import ILexExampleSentence

        fresh = ILexExampleSentence(project.Object(example.Hvo))
        trans = list(fresh.TranslationsOC)
        print("\nSetTranslation: count=%d type=%r text=%r" % (
            len(trans),
            None if trans[0].TypeRA is None else str(trans[0].TypeRA.Guid),
            trans[0].Translation.get_String(project.project.DefaultAnalWs).Text,
        ))
        assert len(trans) == 1
        assert trans[0].Owner.Hvo == example.Hvo
        assert trans[0].Translation.get_String(project.project.DefaultAnalWs).Text == "TEST_988_gloss"
        assert trans[0].TypeRA is None
    finally:
        project.LexEntry.Delete(entry)