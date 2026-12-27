# Issue #1515 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1515 (P2) -- `FLExProject.pyi` reversal accessor typing

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1515** this run)

## RULING (binding)

1. Fix `FLExProject.pyi` reversal wiring: import
   `ReversalIndexOperations` / `ReversalIndexEntryOperations` from
   `flexicon.code.Reversal`; type `ReversalIndexes` / `ReversalEntries`
   accordingly. Remove the phantom `Reversal` accessor and any
   `ReversalOperations` import.
2. Offline ratchet in
   `tests/test_issue1515_flexproject_reversal_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG entry for #1515.

**Out of scope:** `ReversalIndex*.pyi` stub bodies (#1483 / #1485); runtime
behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1515_flexproject_reversal_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)