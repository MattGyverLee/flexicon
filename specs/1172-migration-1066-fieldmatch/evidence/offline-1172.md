# Issue #1172 -- offline evidence

## Command

```bash
cd .worktrees/fix-1172-migration-1066-fieldmatch
python3 -m pytest tests/test_issue1172_migration_1066_field_match_ws_map_offline.py -m "not requires_live_project" -q
```

## `run_mode`

N/A (docs-only ratchet; no live project fixture).

## Result

PASS (ratchet fragments present in `docs/MIGRATION_GUIDE.md`).

## Live LCM

N/A per lex-lead ruling (documentation only).