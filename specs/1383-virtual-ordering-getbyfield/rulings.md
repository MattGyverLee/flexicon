# Issue #1383 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6` + merged `cursor/issue-1381` (includes #1373/#1377/#1379)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (no open `bug`-labeled issues)
- Filed **P2 enhancement #1383** (umbrella **#1276** ``GetByField`` slice)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. ``VirtualOrderingOperations.GetByField(source, field)`` normalizes ``field`` with ``strip()`` and compares to ``IVirtualOrdering.Field`` for rows whose ``SourceRA`` matches ``source`` via existing ``GetBySource`` / ``_same_object`` logic.
2. Return the first matching row or ``None``; do not raise when absent.
3. ``Create`` duplicate detection reuses ``GetByField`` after ``_Resolve``.
4. Branch stacks on merged #1373–#1381 surface (not yet on ``main`` alone).

**Out of scope:** FUNCTION_REFERENCE catalog (#251), list-all orderings for one field name across sources.

## Verification plan

- Offline: ``python3 -m pytest tests/test_issue1383_virtual_ordering_getbyfield_ratchet.py tests/operations/test_issue1383_virtual_ordering_getbyfield_offline.py -m "not requires_live_project" -q``
- Live: ``FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1383_virtual_ordering_getbyfield_live.py -m requires_live_project -q`` on ``target_sandbox`` when FieldWorks available; else **FAIL: unverified**.