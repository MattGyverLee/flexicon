# Issue #1204 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1204 (P3) -- MIGRATION_GUIDE omits #945 AllomorphOperations.Delete lexeme-form promotion

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted authors; #984 ignored as github-actions)
- Filed and selected **P3 #1204** (#945 integrator gap; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section to `docs/MIGRATION_GUIDE.md` documenting
   4.14.0 lexeme-form deletion when alternates exist (#945).
2. Cross-reference existing offline/live tests; do not duplicate CHANGELOG prose.
3. Offline ratchet `tests/test_issue1204_migration_945_offline.py`.
4. Evidence `specs/1204-migration-945-allomorph-delete/evidence/offline-1204.md`.

**Out of scope:** Live LCM on cloud agent; editing `CHANGELOG` or
`API_ISSUES_CATEGORIZED.md`.

## Verification plan

- Offline: `python -m unittest tests.test_issue1204_migration_945_offline -v`
- Live: N/A (docs only)
- Evidence: `specs/1204-migration-945-allomorph-delete/evidence/offline-1204.md`