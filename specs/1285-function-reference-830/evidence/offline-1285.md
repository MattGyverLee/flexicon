# Issue #1285 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1285_function_reference_830_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** Phase 11 `AllomorphOperations` listed form/morph-type helpers only; no #830 inflection-class methods in `FUNCTION_REFERENCE.md`.

**Post-state:** Phase 11 includes #830 affix-only `InflectionClassesRC` contract, `MSA.SetInflectionClass` stem path, and `GetInflectionClasses` / `AddInflectionClass` / `RemoveInflectionClass` entries.

**Result:** PASS (pytest)