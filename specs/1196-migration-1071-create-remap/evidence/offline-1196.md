# Issue #1196 -- offline evidence

## Command

```bash
cd /agent/repos/flexicon/.worktrees/fix-1196-migration-1071-create-remap
python3 -m unittest tests.test_issue1196_migration_1071_create_remap_offline -v
```

## run_mode

N/A (docs-only ratchet; no `requires_live_project`).

## Result

PASS (1/1) on cloud agent 2026-12-20.