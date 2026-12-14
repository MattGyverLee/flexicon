#
#   test_allomorph_delete_lexeme_form_live.py
#
#   LIVE test: AllomorphOperations.Delete on an entry's lexeme form that has
#   alternates promotes the first alternate and removes the deleted form
#   without LcmObjectDeletedException.
#   Uses target_sandbox (tempdir copy of the Target .fwbackup).
#   With FLEXLIBS_REQUIRE_LIVE=1 an unavailable Target FAILS.
#
#   Platform: Python.NET
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


@pytest.mark.live_phase("Allomorph", "delete")
def test_delete_lexeme_form_with_alternates_promotes_first(target_sandbox):
    project = target_sandbox
    ops = project.Allomorphs
    entry = project.LexEntry.Create("TEST_walk", "stem")
    alt1 = ops.Create(entry, "TEST_walked", morphType="stem")
    alt2 = ops.Create(entry, "TEST_walking", morphType="stem")
    alt1_hvo, alt2_hvo = int(alt1.Hvo), int(alt2.Hvo)

    old_lexeme = entry.LexemeFormOA

    ops.Delete(old_lexeme)

    assert not old_lexeme.IsValidObject
    assert int(entry.LexemeFormOA.Hvo) == alt1_hvo
    assert [int(a.Hvo) for a in entry.AlternateFormsOS] == [alt2_hvo]
    assert ops.GetForm(entry.LexemeFormOA) == "TEST_walked"
