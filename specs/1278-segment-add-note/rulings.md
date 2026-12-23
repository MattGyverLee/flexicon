# Issue #1278 -- lex-lead ruling

**Date:** 2026-12-23  
**Issue:** #1278 (P2 enhancement) -- `SegmentOperations` segment-note write API

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** from trusted authors without PR: **#1274–#1279** (MattGyverLee);
  selected **#1278** (narrow write counterpart to shipped `GetNotes`)
- **#1280** excluded (open PR #1359)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add `SegmentOperations.AddNote` creating `ICmBaseAnnotation` via factory,
   `NotesOS.Add`, `Comment` in analysis WS (or explicit `wsHandle`), optional
   `guid` via `_CreateWithGuid`. Expose `CreateNote` as a thin alias.
2. Reject empty/whitespace-only note text; raise when `NotesOS` is absent.
3. Offline ratchet: `tests/operations/test_issue1278_segment_add_note_offline.py`.
4. Live gate: `tests/operations/test_issue1278_segment_add_note_live.py` on
   `target_sandbox` (read back with `Note.GetContent` after `GetNotes`).
5. Minimal `[Unreleased]` **Added** bullet in `CHANGELOG.md`.

**Out of scope:** `FUNCTION_REFERENCE` / `MIGRATION_GUIDE` edits in this slice.

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue1278_segment_add_note_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1278_segment_add_note_live.py -m requires_live_project -q`