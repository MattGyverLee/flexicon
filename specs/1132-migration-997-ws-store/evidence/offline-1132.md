# Issue #1132 -- offline verification

## Command

```bash
python -m pytest tests/test_issue1132_migration_997_ws_store_offline.py -m "not requires_live_project" -q
```

## Result

- `run_mode`: offline (no `FLEXLIBS_REQUIRE_LIVE`)
- PASS: 1/1 unittest

## Live LCM

N/A -- documentation-only change.