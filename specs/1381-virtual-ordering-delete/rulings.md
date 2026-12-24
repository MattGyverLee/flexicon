# Issue #1381 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6` + merged `cursor/issue-1379` (includes #1373/#1377)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** without an open PR: **none** (all trusted slice issues had open PRs)
- Filed **P2 enhancement #1381** (umbrella **#1276** delete slice)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. `VirtualOrderingOperations.Delete(virtual_ordering_or_hvo)` resolves the object, validates virtual-ordering shape, and confirms HVO membership in `IVirtualOrderingRepository.AllInstances()`.
2. Deletion uses `ICmObject.Delete()` inside `_TransactionCM` on the located repository instance.
3. Raise `FP_ParameterError` when the row is absent from the repository.
4. Branch stacks on merged #1373/#1377/#1379 surface (not yet on `main` alone).

**Out of scope:** Alphabetical-sort restore, bulk delete by source, FUNCTION_REFERENCE catalog.

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1381_virtual_ordering_delete_ratchet.py tests/operations/test_issue1381_virtual_ordering_delete_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1381_virtual_ordering_delete_live.py -m requires_live_project -q` on `target_sandbox` when FieldWorks available; else **FAIL: unverified**.