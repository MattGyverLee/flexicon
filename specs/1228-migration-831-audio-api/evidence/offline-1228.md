# Issue #1228 -- offline evidence

**Command:**

```text
python -m pytest tests/test_issue1228_migration_831_audio_api_offline.py tests/operations/test_issue831_example_media_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs + constant string; no live_status.json write)

**Pre-state:** `docs/MIGRATION_GUIDE.md` #831 stated "Purpose-built audio methods are planned for 4.14.0"; `_EXAMPLE_MEDIA_WITHDRAWN` promised dedicated audio methods in 4.14.0.

**Post-state:** Migration section documents no dedicated example-audio Operations API in 4.14.0 and points at `SetExample` + `_EXAMPLE_MEDIA_WITHDRAWN`. Withdrawal constant matches.

**Result:** PASS (pytest output in CI / local run).