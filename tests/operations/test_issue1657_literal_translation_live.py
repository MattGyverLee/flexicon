#
#   test_issue1657_literal_translation_live.py
#
#   Live gate for issue #1657 ExampleOperations literal-translation API.
#
#   Platform: Python.NET, FieldWorks 9+
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1657_"


@pytest.mark.requires_live_project
class TestIssue1657LiteralTranslationLive:
    @pytest.mark.live_phase("ExampleOperations", "write")
    def test_literal_translation_round_trip(self, target_sandbox):
        sandbox = target_sandbox
        entry = sandbox.LexEntry.Create(f"{TEST_PREFIX}lemma")
        try:
            sense = sandbox.Senses.Create(entry, f"{TEST_PREFIX}gloss")
            example = sandbox.Examples.Create(sense, f"{TEST_PREFIX}sentence")
            lit = f"{TEST_PREFIX}word_for_word"

            sandbox.Examples.SetLiteralTranslation(example, lit)
            assert sandbox.Examples.GetLiteralTranslation(example) == lit
        finally:
            sandbox.LexEntry.Delete(entry)