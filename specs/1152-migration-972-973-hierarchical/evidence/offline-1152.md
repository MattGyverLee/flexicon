# Issue #1152 -- offline evidence

## Command

```bash
python3 -m unittest tests.test_issue1152_migration_972_973_offline -v
```

## Result

PASS (1/1)

## run_mode

N/A (docs-only; no `tests/live_status.json` gate)

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at the 4.14.0 `MergeOperations` exception-typing section with no mention of #972 sibling import order or #973 source GUID retention on hierarchical create.

## Post-state

Migration guide contains anchor **Behaviour change: hierarchical import keeps source order and GUIDs (#972, #973, 4.14.0)** with `get_import_order`, `HierarchicalImporter`, and `guid=`. Ratchet test reads the file on disk and passes.