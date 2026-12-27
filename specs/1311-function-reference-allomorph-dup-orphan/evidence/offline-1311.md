# Issue #1311 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1311_function_reference_allomorph_dup_orphan_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** Phase 11 `AllomorphOperations` listed form/morph-type helpers only; no #646
`Duplicate` or #231 `RemoveOrphaned` entries in `FUNCTION_REFERENCE.md`.

**Post-state:** Phase 11 includes `Duplicate` and `RemoveOrphaned` catalog rows with scope notes.

**Result:** PASS (pytest)