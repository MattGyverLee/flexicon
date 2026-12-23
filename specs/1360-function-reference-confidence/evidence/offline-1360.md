# Issue #1360 offline evidence

**Command:**

```
python -m pytest tests/test_issue1360_function_reference_confidence_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline ratchet; no live project session)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` had no `ConfidenceOperations` section.

**Post-state:** Phase 11 documents `project.Confidence` API including notebook-only usage
query and `GetGlossesWithConfidence` rejection.

**Result:** PASS

**Live LCM:** N/A (docs-only per lex-lead ruling)