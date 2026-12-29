# Issue #1642 -- offline evidence

## Command

```
python -m pytest -m "not requires_live_project" tests/operations/test_issue1642_semanticdomain_setnumber_offline.py tests/test_ratchet_stub_parity.py tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (recorded in automation run).

## Live LCM

FAIL: unverified on cron VM (no FieldWorks / `clr`). See `tests/live_status.json` `run_mode`: mock.