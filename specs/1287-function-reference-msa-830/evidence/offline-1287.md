# Offline evidence -- issue #1287

**Command:**

```
python -m pytest tests/test_issue1287_function_reference_msa_830_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; no live_session.json update required for docs-only)

**Pre-state:** `FUNCTION_REFERENCE.md` `MSAOperations` had factory/SetStemMsaPos only.

**Post-state:** Section contains `GetInflectionClass` / `SetInflectionClass` rows with
`IMoStemMsa.InflectionClassRA` and #830 affix cross-reference.

**Result:** PASS (ratchet green).