# Offline evidence: #1192 (migration #978)

## Commands

```text
python -m pytest -m "not requires_live_project" tests/test_issue1192_migration_978_skip_existing_offline.py -q
```

## Result

- `run_mode`: mock (offline ratchet only; docs-only change)
- **PASS**: 1/1 ratchet

## Notes

Live LCM not required per lex-lead ruling (documentation only).