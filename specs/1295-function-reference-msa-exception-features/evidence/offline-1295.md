# Offline evidence -- issue #1295

**Command:**

```
python3 -m pytest tests/test_issue1295_function_reference_msa_exception_features_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; no live_session.json update required for docs-only)

**Pre-state:** `FUNCTION_REFERENCE.md` `MSAOperations` documented create/set helpers only; no exception-feature rows.

**Post-state:** Section contains `GetExceptionFeatures`, `AddExceptionFeature`, and `RemoveExceptionFeature` with `ProdRestrictRC` / `FromProdRestrictRC` / `ToProdRestrictRC` and `ProdRestrictOA` wording.

**Result:** PASS (1 passed, ratchet green).