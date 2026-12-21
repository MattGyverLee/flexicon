# Issue #1236 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1236 (P3) -- RELEASE_NOTES_v4.13.1 falsely promises #831 / #832 4.14.0 helpers

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open issues each have a matching open fix PR)
- Open **P3** **#984** (upstream-watch, `app/github-actions`) -- outside trusted reporters; not a flexicon code defect
- Filed **#1236** (P3): `RELEASE_NOTES_v4.13.1.md` still promised dedicated example-audio Operations methods and a dependent-clause row-fields helper in 4.14.0; neither exists on `main`

## RULING (binding)

1. In `RELEASE_NOTES_v4.13.1.md`, replace the #831 *planned for 4.14.0* sentence with the current contract: no dedicated audio API in 4.14.0; integrators write the file name into the audio writing-system alternative via `Examples.SetExample` (still not live-tested in flexicon features).
2. In the #832 bullet, replace the *helper ... planned for 4.14.0* sentence with: no Operations helper in 4.14.0; set `ClauseType` and Start/End group flags via raw LCM (aligned with #832 / migration-guide intent).
3. Add offline ratchet `tests/test_issue1236_release_notes_831_832_offline.py` forbidding the two stale promise fragments in `RELEASE_NOTES_v4.13.1.md`.
4. **Out of scope:** `CHANGELOG.md` (#1234 / PR #1235), `MIGRATION_GUIDE.md`, Operations modules (open PRs #1226–#1233), new APIs, live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1236_release_notes_831_832_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1236-release-notes-831-832/evidence/offline-1236.md`