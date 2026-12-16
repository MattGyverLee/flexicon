# Issue #998 live verification evidence

**Command (offline gate):**
```
python -m pytest -m "not requires_live_project" -q
python -m pytest tests/operations/test_issue998_feature_spec_guid_offline.py -m "not requires_live_project" -q
FLEXLIBS_REQUIRE_LIVE=1
python -m pytest tests/operations/test_issue998_feature_spec_guid_live.py -m requires_live_project -q
```

**run_mode:** `mock` (cloud agent; no `clr` / FieldWorks on this VM)

**Pre-state:** N/A (write-path not executed live)

**Post-state:** N/A

**Result:** FAIL: unverified — live LCM write/readback not performed on this host.