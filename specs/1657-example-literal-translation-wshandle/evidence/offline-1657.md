# Issue #1657 -- offline evidence

## Command

```
python3 -m pytest -m "not requires_live_project" \
  tests/operations/test_issue1657_literal_translation_wshandle_offline.py -q
```

## Result

PASS (2 tests).

## run_mode

N/A (no live_status.json for offline-only gate).