# Issue #1226 -- offline evidence

**Command:**

```text
python -m pytest tests/test_issue1226_migration_832_dependent_clause_helper_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only; no live_status.json write)

**Pre-state:** `docs/MIGRATION_GUIDE.md` #832 contained "until the 4.14.0 helper arrives".

**Post-state:** Same section states there is no Operations helper in 4.14.0, documents `[WARN]` on Normal `ClauseType`, and shows raw LCM row-field setup after `AddDependentClause`.

**Result:** PASS (see pytest output in commit CI / local run).