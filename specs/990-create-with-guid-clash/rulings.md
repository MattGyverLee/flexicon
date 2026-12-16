# Issue #990 -- lex-lead ruling

**Date:** 2026-12-16  
**Issue:** #990 (P1) -- `_CreateWithGuid` / `_CreateOwnedWithGuid` GUID clash guard  
**Prior art:** PR #999 merged to `main` (pre-create `_GuidAlreadyInProject` lookup)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **#990** (#997 has PR #1005)
- Issue comment (MattGyverLee, 2026-12-16): code fix landed; remain **live evidence** for at least one `_CreateOwnedWithGuid` factory (entry, sense, or POS) and an explicit **[PASS]** line in evidence

## RULING (binding)

1. **No further BaseOperations logic change** in this PR unless live proves a gap; #999's `_GuidAlreadyInProject` gate is the fix.
2. Extend `tests/operations/test_issue990_create_with_guid_live.py` with a **LexEntry.Create(guid=...)** clash case exercising `_CreateOwnedWithGuid` / `ILexEntryFactory`.
3. Update `specs/990-create-with-guid-clash/evidence/live-990.md` with both tests, pre/post LCM read-backs, `run_mode: live`, and a final **`[PASS]`** line when live succeeds.
4. **Out of scope:** #1012 (return replaced GUID to sync callers); sweeping every factory live.

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue990_create_with_guid_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue990_create_with_guid_live.py -m requires_live_project -q`