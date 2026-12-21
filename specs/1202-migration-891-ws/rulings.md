# Issue #1202 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1202 (P3) -- MIGRATION_GUIDE omits #891 per-writing-system sync copy

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted authors; #984 ignored as github-actions)
- Filed and selected **P3 #1202** (#891 / #939 / #928 integrator gap; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section to `docs/MIGRATION_GUIDE.md` documenting
   4.14.0 per-writing-system merge copy (#891) and the #939 / #928 path table.
2. Cross-reference #929 `ws_map` and #1194 #941/#952 surface without duplicating
   those sections.
3. Offline ratchet `tests/test_issue1202_migration_891_ws_offline.py`.
4. Evidence `specs/1202-migration-891-ws/evidence/offline-1202.md`.

**Out of scope:** Live LCM on cloud agent; editing `CHANGELOG` or
`API_ISSUES_CATEGORIZED.md`.

## Verification plan

- Offline: `python -m unittest tests.test_issue1202_migration_891_ws_offline -v`
- Live: N/A (docs only)
- Evidence: `specs/1202-migration-891-ws/evidence/offline-1202.md`