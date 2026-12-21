# Issue #1170 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1170 (P3) -- MIGRATION_GUIDE omits #1074 CompareTo `ws_map` reconciliation

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (fixed issues have PRs or are closed)
- Filed and selected **P3 #1170** (#1074 behaviour on `main`; trustworthy author cursor)

Untrusted issues (for example **#984** from github-actions) ignored per automation policy.

## RULING (binding)

**Problem:** Upgraders passing `ws_map` on compare/sync (#1064) may not know
that the CompareTo fast path now filters multistring and `TranslationsOC`
differences through the same map (#1074), distinct from merge `update_object`
gates tracked in **#1122**.

**Fix:**

1. Append **Behaviour Change: CompareTo diff honours `ws_map` (issue #1074,
   4.14.0)** to `docs/MIGRATION_GUIDE.md` with before/after and a
   `SyncEngine.compare` / `sync` example.
2. Offline ratchet `tests/test_issue1170_migration_1074_compareto_ws_map_offline.py`
   pinning required fragments.
3. Evidence `specs/1170-migration-1074-compareto/evidence/offline-1170.md`.

**Out of scope:** Live LCM (docs-only); broad **#1114** section content (sibling
pointer only).

## Verification plan

- Offline: `python3 -c` import ratchet test function (see evidence)
- Live: **N/A** (docs-only)