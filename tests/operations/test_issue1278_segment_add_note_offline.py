#
#   test_issue1278_segment_add_note_offline.py
#
#   Offline ratchet for issue #1278 SegmentOperations.AddNote / CreateNote.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SEGMENT_OPS = REPO_ROOT / "flexicon" / "code" / "TextsWords" / "SegmentOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1278_segment_add_note_live.py"
)


def test_issue1278_add_note_surface_pinned():
    text = SEGMENT_OPS.read_text(encoding="utf-8")
    for frag in (
        "def AddNote(self, segment_or_hvo, text, wsHandle=None, guid=None):",
        "ICmBaseAnnotationFactory",
        "segment_obj.NotesOS.Add(note)",
        "def CreateNote(self, segment_or_hvo, text, wsHandle=None, guid=None):",
        "Note text cannot be empty",
    ):
        assert frag in text, f"SegmentOperations missing #1278 fragment: {frag!r}"


def test_issue1278_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1278"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "AddNote" in text
    assert "requires_live_project" in text
    assert "GetNotes" in text