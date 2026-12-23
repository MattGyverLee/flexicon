#
#   test_issue1278_segment_add_note_live.py
#
#   Live verification for issue #1278 SegmentOperations.AddNote round-trip.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1278_"


class TestIssue1278SegmentAddNoteLive:
    """AddNote must persist ICmBaseAnnotation on segment NotesOS."""

    @pytest.mark.live_phase("SegmentOperations", "modify")
    def test_add_note_round_trip_via_get_notes_and_note_get_content(
        self, target_sandbox
    ):
        note_text = f"{TEST_PREFIX}segment note body"
        text = target_sandbox.Texts.Create(f"{TEST_PREFIX}text")
        para = target_sandbox.Paragraphs.Create(text, f"{TEST_PREFIX}One sentence.")
        segments = list(target_sandbox.Segments.GetAll(para))
        assert segments, "expected at least one segment"
        segment = segments[0]

        before = len(target_sandbox.Segments.GetNotes(segment))
        created = target_sandbox.Segments.AddNote(segment, note_text)
        after_notes = target_sandbox.Segments.GetNotes(segment)
        assert len(after_notes) == before + 1
        assert created in after_notes

        read_back = target_sandbox.Notes.GetContent(created)
        assert read_back == note_text