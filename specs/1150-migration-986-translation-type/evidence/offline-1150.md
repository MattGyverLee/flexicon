# Issue #1150 -- offline evidence

## Command

```bash
python -m unittest tests.test_issue1150_migration_986_translation_type_offline -v
```

## Result

PASS (1/1)

## run_mode

N/A (docs-only; no `tests/live_status.json` gate)

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at the 4.14.0 `MergeOperations` exception-typing section with no mention of #986 example translation type or untyped-row handling.

## Post-state

Migration guide contains anchor **Behaviour change: example translation rows keep untyped text (#986, 4.14.0)** with ``strict_translation_types``, ``TypeRA``, and ``FP_ParameterError``. Ratchet test reads the file on disk and passes.