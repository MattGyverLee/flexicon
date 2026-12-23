# Issue #1355 offline evidence

**Command:**

```
python -m pytest tests/test_issue1355_function_reference_lexreference_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline ratchet; no live project session)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` had no `LexReferenceOperations` section.

**Post-state:** Phase 2 documents `project.LexReferences` API including sync `owner_guid` / `targets_rs`.

**Result:** PASS

**Live LCM:** N/A (docs-only per lex-lead ruling)