# Issue #1071 -- offline evidence (cron)

**Date:** 2026-12-17

## Commands

```
cd .worktrees/fix-1071-sync-create-translation-guid
python -m pytest tests/test_issue1071_sync_create_translation_guid_offline.py --noconftest -q
python -m pytest flexicon/sync/tests/test_sync_engine_translation_guid_remap.py -q
```

## Result

PASS: 2/2 AST ratchet (`tests/test_issue1071_sync_create_translation_guid_offline.py --noconftest`).

`flexicon/sync/tests/test_sync_engine_translation_guid_remap.py` not run on cloud (no `clr`).

## Live

FAIL: unverified (no FieldWorks runtime on cloud agent).