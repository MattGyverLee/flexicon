# Evidence: #1122 offline

**Date:** 2026-12-18  
**run_mode:** N/A (docs-only; no live session)

## Command

```
python3 -m unittest tests.test_issue1122_migration_compareto_gates_offline -v
```

## Result

PASS (1/1)

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at issue #954; no section on
`update_object` CompareTo gates.

## Post-state

New section **Behaviour change: `MergeOperations.update_object` CompareTo gates (4.14.0)**
documents #1076, #1084, #1082 and `SyncEngine.sync` keyword forwarding.