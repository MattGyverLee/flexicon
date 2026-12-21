# Issue #1239 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1239_api_issues_832_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** `docs/API_ISSUES_CATEGORIZED.md` #832 workaround column ended with `until the 4.14.0 helper`.

**Post-state:** Same row states `no Operations helper sets those row fields in 4.14.0` and documents raw LCM for row fields.

**Result:** PASS (see pytest output in CI / local run).