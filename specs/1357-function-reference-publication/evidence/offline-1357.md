# Issue #1357 offline evidence

**Command:**

```text
python -m pytest tests/test_issue1357_function_reference_publication_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no live plugin session; docs-only slice)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` had no `### PublicationOperations` section.

**Post-state:** Phase 12 section present; ratchet pins Abbreviation/SortKey/default-order/Comment/sync rows.

**Result:** PASS (see pytest output in CI / local run).

**Live LCM:** N/A (docs-only per lex-lead ruling)