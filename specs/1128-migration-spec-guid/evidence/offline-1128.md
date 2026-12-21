# Issue #1128 -- offline evidence

**Date:** 2026-12-18  
**run_mode:** N/A (documentation only; no live session)

## Command

```
cd .worktrees/fix-1128-migration-spec-guid
python -m pytest tests/test_issue1128_migration_spec_guid_offline.py -m "not requires_live_project" -q
```

## Result

PASS (1 test).

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at issue #954 merge-error migration with no
`SpecGuid` guidance for grammar feature-structure sync.

## Post-state

New section **New: C4 grammar `SpecGuid` on feature-structure sync (4.14.0)**
documents export (#1068) and apply (#998/#1026) with a payload example.