# Offline evidence -- issue #1293

**Command:**

```
python -m pytest tests/test_issue1293_function_reference_msa_getall_orphan_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; no live_session.json update required for docs-only)

**Pre-state:** `FUNCTION_REFERENCE.md` `MSAOperations` documented create/set helpers only; no `GetAll` or `RemoveOrphaned`.

**Post-state:** Section contains both entries with `MorphoSyntaxAnalysesOC`, `MSACollection`, `RemoveOrphanedResult`, and morph-bundle cross-check wording.

**Result:** PASS (ratchet green).