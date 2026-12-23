# Offline evidence -- issue #1343

**Command:**

```
python -m pytest tests/test_issue1343_function_reference_wfi_gloss_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (from default `tests/live_status.json`; docs-only slice)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` Phase 9 had no `### WfiGlossOperations` heading.

**Post-state:** Phase 9 contains `project.WfiGlosses.*` catalog rows including Duplicate and #251 sync pair; ratchet passes.

**Result:** PASS