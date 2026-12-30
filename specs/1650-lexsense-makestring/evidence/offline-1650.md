# Offline evidence -- issue #1650

## Command

```text
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1650_lexsense_makestring_offline.py
```

## run_mode

See `tests/live_status.json` after full offline suite if needed.

## Result

**PASS** -- 2 passed (cron VM, 2026-12-30).