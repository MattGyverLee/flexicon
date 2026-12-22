# Issue #1307 -- offline evidence

**Command:**

```bash
python3 -m pytest tests/test_issue1307_function_reference_allomorph_581_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** Phase 11 `AllomorphOperations` listed form/morph-type helpers only; no #581
`GetOwningEntry` or required-features entries in `FUNCTION_REFERENCE.md`.

**Post-state:** Phase 11 includes `OwnerOfClass` navigation, #581 affix-only contract, and
`GetRequiredFeatures` / `SetRequiredFeatures` catalog rows.

**Result:** PASS (pytest)