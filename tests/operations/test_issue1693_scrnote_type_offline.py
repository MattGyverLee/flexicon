#
#   test_issue1693_scrnote_type_offline.py
#
#   Offline ratchet for issue #1693: ScrNote Create assigns AnnotationTypeRA;
#   GetType reads it back as a normalized slug.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Scripture" / "ScrNoteOperations.py"


def test_create_assigns_annotation_type_ra():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def Create(")
    end = text.index("\n    @OperationsMethod\n    def Delete", start)
    block = text[start:end]
    assert "AnnotationTypeRA" in block
    assert "__FindAnnotationDefnForType(type)" in block
    assert 'f"Note type \'{type}\' not found' in block


def test_gettype_reads_annotation_type_ra_not_hardcoded_note():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetType(")
    end = text.index("\n    @OperationsMethod\n    def Resolve", start)
    block = text[start:end]
    assert "AnnotationTypeRA" in block
    assert '__TypeSlug(defn_name)' in block
    assert 'return "note"' not in block


def test_issue1693_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1693_scrnote_type_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetType" in body
    assert "Create" in body