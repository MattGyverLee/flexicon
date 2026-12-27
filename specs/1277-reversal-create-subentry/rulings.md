# Issue #1277 -- lex-lead ruling

**Date:** 2026-12-23  
**Issue:** #1277 (P2) -- ReversalIndexEntryOperations: no CreateSubentry / parent-entry overload

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** without an open PR: **#1277** selected (#1274-#1276, #1278-#1280 have open PRs or are in flight)
- Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Add `CreateSubentry(parent_entry_or_hvo, form, sense=None, wsHandle=None, guid=None)` on `ReversalIndexEntryOperations`, mirroring `Create` factory/form/sense/guid behaviour but attaching via `parent.SubentriesOS.Add` instead of `index.EntriesOC.Add`.
2. Default `wsHandle` from the parent entry's reversal index (reuse `__GetEntryWS`).
3. Do not extend `Create(index, ...)` with a parent overload in this slice -- dedicated method matches `docs/REVERSAL_API_MIGRATION.md` and keeps the index-only contract on `Create`.
4. Tests: offline mock proof of `SubentriesOS.Add`; live Target sandbox round-trip read-back of form and collection membership.

**Live LCM on cloud VM:** **FAIL: unverified** -- no FieldWorks/pythonnet on Linux agent; offline gate required; live evidence file records blocker.