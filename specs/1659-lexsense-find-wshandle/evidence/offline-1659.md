# Offline evidence -- issue #1659

## Command

```text
python3 -m pytest -m "not requires_live_project" -q tests/operations/test_issue1659_lexsense_find_wshandle_offline.py
```

## run_mode

`tests/live_status.json` reports `"run_mode": "mock"` on cron VM (no FieldWorks).

## Result

**PASS** -- offline ratchet green (cron VM, 2026-12-30).