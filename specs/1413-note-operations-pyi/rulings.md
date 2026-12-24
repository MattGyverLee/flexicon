# Issue #1413 -- lex-lead ruling

## Classification

- **Kind:** typing / static-analysis bug (phantom API on `.pyi`)
- **Priority:** P2 (workaround: read `NoteOperations.py`; no runtime failure)
- **Live LCM:** N/A -- stub-only; no Operations write path touched

## Diagnosis

`NoteOperations.pyi` was generated from an obsolete generic template. It
advertises `Find`, `Exists`, `GetName`, `SetName`, and `GetGUID`, which are
not public methods on `NoteOperations`. The runtime class exposes discussion
note workflows (`GetContent`, `AddReply`, `GetGuid`, sync `CompareTo`, etc.).

## Resolution

- Replace the stub with explicit signatures for every public method on
  `NoteOperations.py`.
- Add an offline AST ratchet so `.py` and `.pyi` public method sets stay
  aligned and phantom names cannot return.

## Verification

- Offline: `python -m pytest tests/test_issue1413_note_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)