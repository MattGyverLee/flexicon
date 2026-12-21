# Issue #1146 -- offline evidence

## Command

```bash
python3 -m unittest tests.test_issue1146_migration_fieldworks_not_found_offline -v
```

## Result

PASS (1/1)

## run_mode

N/A (docs-only; no `tests/live_status.json` gate)

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at the 4.14.0 `MergeOperations` exception-typing section with no mention of `FP_FieldWorksNotFoundError`.

## Post-state

Migration guide contains anchor **Added: `FP_FieldWorksNotFoundError` when FieldWorks is missing (4.14.0)** with `.path` / `.source` and `FP_ProjectError` handler notes. Ratchet test reads the file on disk and passes.