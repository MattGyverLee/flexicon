#
#   test_issue1364_function_reference_notes_offline.py
#
#   Pins NoteOperations catalog rows in docs/FUNCTION_REFERENCE.md
#   (issue #1364).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### NoteOperations"
_PHASE_12 = "## Phase 12: Translation Types, Semantic Domains & Possibility Lists"

_REQUIRED_FRAGMENTS = (
    ("accessor GetAll", "`project.Notes.GetAll(owner_object)`"),
    ("create", "`project.Notes.Create(owner_object, content, wsHandle=None)`"),
    ("delete", "`project.Notes.Delete(note)`"),
    ("duplicate", "`project.Notes.Duplicate(note_or_hvo, insert_after=True, deep=True)`"),
    ("threading add", "`project.Notes.AddReply(parent_note, content, wsHandle=None)`"),
    ("threading list", "`project.Notes.GetReplies(note)`"),
    ("AnnotationsOC fallback", "`LangProject.AnnotationsOC`"),
    ("BeginObjectRA", "`BeginObjectRA`"),
    ("scripture replies", "`IScrScriptureNote.ResponsesOS`"),
    ("sync export", "`project.Notes.GetSyncableProperties(item, include_stored_inactive=False)`"),
    ("sync compare", "`project.Notes.CompareTo(item1, item2, ops1=None, ops2=None)`"),
)


def _notes_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(f"\n\n---\n\n{_PHASE_12}", start)
    return text[start:end]


def test_function_reference_note_operations_catalog():
    text = _REFERENCE.read_text(encoding="utf-8")
    assert _SECTION_START in text, (
        "docs/FUNCTION_REFERENCE.md is missing ### NoteOperations"
    )
    section = _notes_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md NoteOperations section is missing "
        f"required fragments: {missing}"
    )