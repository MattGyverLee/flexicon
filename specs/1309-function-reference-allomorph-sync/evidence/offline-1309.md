# Issue #1309 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1309_function_reference_allomorph_sync_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** Phase 11 `AllomorphOperations` listed form/morph-type helpers only; no #251
sync trio in `FUNCTION_REFERENCE.md`.

**Post-state:** Phase 11 includes combined `GetSyncableProperties` / `ApplySyncableProperties` /
`CompareTo` entry with affix-only `MsEnvFeatures` key-pair note.

**Result:** PASS (pytest)