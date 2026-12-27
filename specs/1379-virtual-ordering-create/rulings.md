# Issue #1379 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6` + merged `cursor/issue-1377` (includes #1373 read)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** without an open PR: **none** (all slice issues had open PRs)
- Filed **P2 enhancement #1379** (umbrella **#1276** create slice)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. `VirtualOrderingOperations.Create(source, field, guid=None)` uses `IVirtualOrderingFactory` via `ServiceLocator`.
2. Sets `SourceRA` and `Field` inside `_TransactionCM`; unowned class -- no owner `Add`.
3. Reject duplicate `(source, Field)` via `GetBySource` + field-name match (`FP_ParameterError`).
4. Branch stacks on merged #1373/#1377 surface (not yet on `main` alone).

**Out of scope:** `ItemsRS` population at create, delete/alphabetical-sort restore, FUNCTION_REFERENCE.

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1379_virtual_ordering_create_ratchet.py tests/operations/test_issue1379_virtual_ordering_create_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1379_virtual_ordering_create_live.py -m requires_live_project -q` on `target_sandbox` when FieldWorks available; else **FAIL: unverified**.