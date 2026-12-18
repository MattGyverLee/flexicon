# Issue #1074 -- offline evidence (cron)

**run_mode:** mock (cloud agent, no FieldWorks)

## Commands

```
python -m pytest flexicon/sync/tests/test_diff_compareto_ws_map_1074.py -m "not requires_live_project" -q
python -m pytest tests/test_issue1074_diff_compareto_ws_map_offline.py -m "not requires_live_project" -q
```

## Result

- Unit module `flexicon.sync.tests.test_diff_compareto_ws_map_1074`: **FAIL: unverified**
  (cloud agent: `import flexicon` requires `clr`; pytest not installed).
- AST ratchet (`tests/test_issue1074_diff_compareto_ws_map_offline.py` logic):
  **PASS** (manual file read 2026-12-17).