# Issue #1241 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1241 (P3) -- `_EXAMPLE_MEDIA_WITHDRAWN` promises unavailable 4.14.0 audio API

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed **#1241** (P3): runtime DeprecationWarning text still promised dedicated example
  audio methods in 4.14.0 after #831 withdrawal (migration guide fix **#1228** is on a
  separate open PR; the constant on `main` was still stale)

## RULING (binding)

1. Rewrite `_EXAMPLE_MEDIA_WITHDRAWN` in `ExampleOperations.py` to state **no** dedicated
   audio Operations methods ship in 4.14.0, keep the `SetExample` audio writing-system route,
   and retain the 5.0 removal notice.
2. Update `tests/operations/test_issue831_example_media_offline.py` expectations accordingly.
3. Add offline unittest ratchet `tests/test_issue1241_example_831_withdrawal_offline.py`
   banning false "planned for 4.14.0" helper phrasing in that module.
4. **Out of scope:** `docs/MIGRATION_GUIDE.md` (#1228), behaviour of withdrawn methods, live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1241_example_831_withdrawal_offline.py tests/operations/test_issue831_example_media_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1241-example-831-withdrawal/evidence/offline-1241.md`