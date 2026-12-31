# Issue #1667 -- lex-lead ruling

**Date:** 2026-12-30  
**Issue:** #1667 (P2 bug) -- `ScrNoteOperations.Unresolve` missing

## Triage (cron)

- Open P0--P1 bugs without PR: #1657, #1659, #1661, #1663, #1665 (each has open PR).
- #1548 is `ready-for-human` (CI), not a code bug slice.
- Filed **#1667** (`Unresolve` missing; `Resolve` docstring already references it).

## RULING (binding)

1. Add `Unresolve(note_or_hvo)` symmetric to `Resolve`: same validation, set
   `ResolutionStatus = 0` when the property exists (pairing with `Resolve`'s `1`).
2. Update `.pyi`, `FUNCTION_REFERENCE`, and minimal `[Unreleased]` CHANGELOG only.
3. Offline ratchet: `tests/operations/test_issue1667_scrnote_unresolve_offline.py`.
4. Live gate: `tests/operations/test_issue1667_scrnote_unresolve_live.py` on
   `sena3_sandbox` (resolve an existing note, unresolve, read back `IsResolved`).

**Out of scope:** `MIGRATION_GUIDE` (new method, no breaking change).

## Verification plan

- Offline: `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1667_scrnote_unresolve_offline.py`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1667_scrnote_unresolve_live.py -m requires_live_project -q`