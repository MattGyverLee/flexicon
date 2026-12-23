# Issue #1353 offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1353_function_reference_etymology_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline ratchet; no live project session)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` had no `EtymologyOperations` section.

**Post-state:** Phase 2 documents `project.Etymology` API including sync **Source** → `LanguageNotes`.

**Result:** PASS

**Live LCM:** N/A (docs-only per lex-lead ruling)