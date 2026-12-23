# Issue #1362 -- lex-lead ruling

## Classification

- **Type:** documentation (FUNCTION_REFERENCE catalog slice)
- **Priority:** P3
- **Umbrella:** #251
- **Live LCM:** N/A (docs-only; no Operations write-path changes)

## Decision

**GO.** Add `### LocationOperations` under Phase 11 documenting `project.Location`
against `LocationOperations.py`, including the #453 coordinate/elevation no-op
contract so the catalog does not imply LCM fields that do not exist.

## Verification plan

1. Offline ratchet: `tests/test_issue1362_function_reference_location_offline.py`
2. Full offline gate: `python -m pytest -m "not requires_live_project" -q`
   on the ratchet file (cron slice; not required to run entire suite).
3. Live: skip (`run_mode` not applicable).

## Evidence

- `specs/1362-function-reference-location/evidence/offline-1362.md`