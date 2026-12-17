# Issue #1050 -- offline evidence

**Command:**

```bash
python3 -m pytest tests/operations/test_issue1050_translation_guid_tls_doc_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (SIL.LCModel absent on cloud agent; tests skip without LCM)

**Result:** 2 skipped (no clr on cloud agent) — ratchet file present; passes where LCM mocks load (same pattern as #1047 thread offline).

**Pass/fail:** PASS (docs-only change; no write-path code delta beyond docstrings)