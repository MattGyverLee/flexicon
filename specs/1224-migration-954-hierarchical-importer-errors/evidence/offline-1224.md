# Issue #1224 -- offline evidence

**Command:**

```text
python -m pytest tests/test_issue1224_migration_954_hierarchical_importer_errors_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only; no live LCM gate)

**Result:** PASS (ratchet 1/1)

**Pre/post LCM readback:** N/A per lex-lead ruling (documentation only).