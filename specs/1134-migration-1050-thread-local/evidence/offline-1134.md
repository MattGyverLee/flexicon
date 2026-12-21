# Issue #1134 -- offline evidence

## Command

```bash
cd .worktrees/fix-1134-migration-1050-thread-local
python -m pytest tests/test_issue1134_migration_1050_thread_local_offline.py -m "not requires_live_project" -q
```

## Result

PASS (1 test).

## Live

N/A (documentation only).