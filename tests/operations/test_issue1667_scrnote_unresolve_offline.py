#
#   test_issue1667_scrnote_unresolve_offline.py
#
#   Issue #1667: ScrNoteOperations must expose Unresolve paired with Resolve.
#
#   Copyright 2026
#

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCRNOTE_OPS = REPO_ROOT / "flexicon" / "code" / "Scripture" / "ScrNoteOperations.py"
LIVE_GATE = (
    REPO_ROOT
    / "tests"
    / "operations"
    / "test_issue1667_scrnote_unresolve_live.py"
)


def _method_source(name: str) -> str:
    text = SCRNOTE_OPS.read_text(encoding="utf-8")
    marker = f"def {name}(self, note_or_hvo):"
    start = text.index(marker)
    rest = text[start + len(marker) :]
    return rest.split("\n    def ", 1)[0]


def test_issue1667_unresolve_method_exists_and_clears_resolution_status():
    block = _method_source("Unresolve")
    assert "@OperationsMethod" in SCRNOTE_OPS.read_text(encoding="utf-8").split(
        "def Unresolve(self, note_or_hvo):", 1
    )[0][-120:]
    assert '_Resolve(note_or_hvo, "ScrScriptureNote")' in block
    assert "ResolutionStatus" in block
    assert "note.ResolutionStatus = 0" in block
    assert '_TransactionCM("Unresolve scripture note")' in block


def test_issue1667_resolve_still_sets_resolution_status_one():
    block = _method_source("Resolve")
    assert "note.ResolutionStatus = 1" in block


def test_issue1667_live_gate_module_exists():
    assert LIVE_GATE.is_file(), "missing live gate module for #1667"
    text = LIVE_GATE.read_text(encoding="utf-8")
    assert "Unresolve" in text
    assert "IsResolved" in text
    assert "requires_live_project" in text