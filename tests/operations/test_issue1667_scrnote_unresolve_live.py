#
#   test_issue1667_scrnote_unresolve_live.py
#
#   Live gate for issue #1667: ScrNoteOperations.Unresolve reopens notes.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def _first_note(sandbox):
    for book in sandbox.ScrBooks.GetAll():
        for note in sandbox.ScrNotes.GetAll(book):
            return book, note
    return None, None


@pytest.mark.requires_live_project
class TestIssue1667ScrNoteUnresolveLive:
    @pytest.mark.live_phase("ScrNoteOperations", "write")
    def test_unresolve_clears_is_resolved(self, sena3_sandbox):
        sandbox = sena3_sandbox
        if not sandbox.writeEnabled:
            pytest.skip("sandbox is read-only")

        _book, note = _first_note(sandbox)
        if note is None:
            pytest.skip("Sena 3 sandbox has no scripture notes")

        was_resolved = sandbox.ScrNotes.IsResolved(note)
        try:
            sandbox.ScrNotes.Resolve(note)
            assert sandbox.ScrNotes.IsResolved(note)

            sandbox.ScrNotes.Unresolve(note)
            assert not sandbox.ScrNotes.IsResolved(note)
        finally:
            if was_resolved:
                sandbox.ScrNotes.Resolve(note)
            elif sandbox.ScrNotes.IsResolved(note):
                sandbox.ScrNotes.Unresolve(note)