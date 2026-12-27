# Issue #1377 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6` + `#1373` read merge

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none**
- Filed **P2 enhancement #1377** (umbrella **#1276** sync slice)

## RULING (binding)

1. `GetSyncableProperties` emits `Field` and `MemberGuids`.
2. `ApplySyncableProperties` rebuilds `ItemsRS`; warn-skip missing GUIDs.
3. Branch includes merged `cursor/issue-1373` read surface.

**Out of scope:** factory/create, `CompareTo`, FUNCTION_REFERENCE.

## Verification plan

- Offline ratchet + mocked apply tests
- Live: FAIL: unverified on Linux cloud agent