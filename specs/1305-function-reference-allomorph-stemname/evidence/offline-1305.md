# Offline verification — issue #1305

**Command:**

```bash
python3 -m pytest tests/test_issue1305_function_reference_allomorph_stemname_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session; docs-only slice)

**Pre-state:** Phase 11 `AllomorphOperations` lacked `GetStemName` / `SetStemName` rows.

**Post-state:** Ratchet asserts contract phrases present in `docs/FUNCTION_REFERENCE.md`.

**Result:** PASS (1/1)