# Issue #1555 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1555 (P3 bug) -- `MIGRATION_GUIDE` missing segment note write migration (#1278)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** **bug** issues without an open PR: **none** (open bug queue empty;
  #1553 has PR #1554, #1549 has PR #1550)
- Self-filed **#1555** (documentation gap; feature shipped as **#1278**)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Append a **New:** migration section at the bottom of `docs/MIGRATION_GUIDE.md` for
   `project.Segments.AddNote` / `CreateNote` vs raw `NotesOS` + factory, including
   optional `guid` and `GetNotes` read-back pointer.
2. Offline ratchet: `tests/test_issue1555_migration_guide_segment_addnote_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md` only.
4. Do **not** edit `FUNCTION_REFERENCE.md` in this slice (owned by **#1553** / PR #1554).

**Out of scope:** Runtime or `.pyi` changes; live LCM (docs-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1555_migration_guide_segment_addnote_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only per lex-lead ruling)