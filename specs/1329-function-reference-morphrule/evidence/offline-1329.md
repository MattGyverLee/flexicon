# Offline evidence -- issue #1329

**Command:**

```
python -m pytest tests/test_issue1329_function_reference_morphrule_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no `FLEXLIBS_REQUIRE_LIVE`; docs-only slice)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` Phase 5 `MorphRuleOperations` was an unread stub.

**Post-state:** Same section documents enumeration, create/mutate, `Duplicate`, and sync trio
with ratchet phrases (#251, #449, #646, #874, #935).

**Result:** PASS (1 test)