# Issue #1174 -- offline evidence

## Command

```bash
cd .worktrees/fix-1174-migration-949-ws
python3 -m pytest tests/test_issue1174_migration_949_ws_compare_offline.py -m "not requires_live_project" -q
```

## `run_mode`

N/A (docs-only ratchet; no live project fixture).

## Result

PASS (ratchet fragments present in `docs/MIGRATION_GUIDE.md`).

## Live LCM

N/A per lex-lead ruling (documentation only).