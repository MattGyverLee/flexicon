# Issue #1249 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1249_pronunciation_usage_icmmedia_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only change). `tests/live_status.json` unchanged.

**Pre-state:** Usage guide method summary listed `ICmFile` for `GetMediaFiles` /
`AddMediaFile`; example used `m.InternalPath` on collection elements.

**Post-state:** Ratchet passes; usage guide requires `ICmMedia` typing and
`MediaFileRA.InternalPath` in examples.

**Result:** PASS (1 test)