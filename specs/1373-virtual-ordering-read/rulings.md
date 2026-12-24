# Issue #1373 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (no open `bug`-label issues)
- Filed and selected **P2 enhancement #1373** (slice of umbrella **#1276**): read
  enumeration for `IVirtualOrdering` — no open PR mentions VirtualOrdering or #1276

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Add `VirtualOrderingOperations` with `GetAll`, `GetDescriptor`, `GetBySource`
   on `FLExProject.VirtualOrdering`, backed by `IVirtualOrderingRepository.AllInstances()`.
2. Descriptor keys: `guid`, `source_guid`, `field`, `member_guids` (from `ItemsRS`).
3. Write/sync/create paths remain on #1276.

**Out of scope:** `GetSyncableProperties`, create/apply, FUNCTION_REFERENCE catalog (#251).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1373_virtual_ordering_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1373_virtual_ordering_live.py -m requires_live_project -q` on Windows/FieldWorks host