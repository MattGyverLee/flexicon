# #1218 offline verification

**run_mode:** mock (docs-only; no live LCM)

## Command

```
python -m pytest tests/test_issue1218_migration_967_adhoc_prohibition_name_offline.py -m "not requires_live_project" -q
```

## Result

**PASS** — 1 passed (`python3 -m pytest tests/test_issue1218_migration_967_adhoc_prohibition_name_offline.py -m "not requires_live_project" -q`)

## Live LCM

N/A per lex-lead ruling (documentation-only change).