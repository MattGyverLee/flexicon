# Offline evidence -- issue #1297

**Command:**

```
python3 -m pytest tests/test_issue1297_function_reference_msa_feature_getters_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; no live_session.json update required for docs-only)

**Pre-state:** `FUNCTION_REFERENCE.md` `MSAOperations` documented create/set helpers only; no #544 getter rows.

**Post-state:** Section contains `GetStemFeatures`, `GetInflAffFeatures`, `GetDerivFromFeatures`, `GetDerivToFeatures`, and `GetFeatures` with LCM property names and `MakeFeatStruc` wording.

**Result:** PASS (1 passed, ratchet green).