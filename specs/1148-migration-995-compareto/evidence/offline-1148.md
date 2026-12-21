# Issue #1148 -- offline evidence

## Command

```bash
python -m unittest tests.test_issue1148_migration_995_compareto_offline -v
```

## Result

PASS (1/1)

## run_mode

N/A (docs-only; no `tests/live_status.json` gate)

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at the 4.14.0 `MergeOperations` exception-typing section with no mention of `ExampleOperations.CompareTo` ``guid_only_keys`` (#995).

## Post-state

Migration guide contains anchor **Behaviour change: `ExampleOperations.CompareTo` flags translation Guid-only drift (#995, 4.14.0)** with ``guid_only_keys``, ``TranslationsOC``, and ``translation_guid_replacements`` pointers. Ratchet test reads the file on disk and passes.