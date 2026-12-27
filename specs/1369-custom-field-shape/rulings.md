# Issue #1369 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** cursor/issue-1369 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2 bugs** without an open PR: **none** (only P2 enhancements #1274-#1276)
- Filed slice **#1369** under umbrella **#1274** (read-side field shape only)

Untrusted open issues ignored per automation policy.

## RULING (binding)

**In scope:** Add ``GetFieldShape(field_id)`` on ``CustomFieldOperations`` using ``IFwMetaDataCacheManaged.GetFieldWs``, ``GetFieldListRoot``, ``GetDstClsId``, and ``GetDstClsName`` alongside existing ``GetFieldType``.

**Out of scope:** ``CreateField`` with ``destinationClass`` (#1274), ``GetAllFields`` tuple extension (callers can pair ``GetAllFields`` + ``GetFieldShape``), GramTrans deletions.

## Verification plan

- Offline: ``python -m pytest tests/operations/test_issue1369_custom_field_shape_offline.py -m "not requires_live_project" -q``
- Live: ``FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1369_custom_field_shape_live.py -m requires_live_project -q`` when FieldWorks present; else **FAIL: unverified** on cloud Linux.