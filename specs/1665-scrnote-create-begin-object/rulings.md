# Issue #1665 -- lex-lead ruling

**Date:** 2026-12-30  
**Issue:** #1665 (P1 bug) -- `ScrNoteOperations.Create` ignores `paragraph_or_hvo`

## Triage (cron)

- Open P0--P1 bugs without PR: #1657, #1659, #1661, #1663 (each has open PR).
- Filed **#1665** (paragraph anchor slice; orthogonal to #1661 container path).

## RULING (binding)

1. After `annotations.NotesOS.Add(new_note)`, set `new_note.BeginObjectRA =
   paragraph` when the property exists (same anchor pattern as
   `NoteOperations.Create`).
2. Do not expand scope to `BeginRef`/`BCVRef` or `type=` mapping in this slice.
3. Offline ratchet: `tests/operations/test_issue1665_scrnote_create_begin_object_offline.py`.
4. Live gate: `tests/operations/test_issue1665_scrnote_create_begin_object_live.py`
   on `target_sandbox` (read `BeginObjectRA.Hvo` after create).
5. Minimal `[Unreleased]` **Fixed** bullet in `CHANGELOG.md`; one-line
   `FUNCTION_REFERENCE` clarification under `ScrNotes.Create`.

**Out of scope:** `MIGRATION_GUIDE` (behaviour matches documented API).

## Verification plan

- Offline: `python3 -m pytest -m "not requires_live_project" -q tests/operations/test_issue1665_scrnote_create_begin_object_offline.py`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1665_scrnote_create_begin_object_live.py -m requires_live_project -q`