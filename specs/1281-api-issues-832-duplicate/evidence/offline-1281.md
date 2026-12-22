# Issue #1281 offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1281_api_issues_832_duplicate_offline.py tests/test_issue1239_api_issues_832_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only; no live fixture)

**Pre-state:** Two Category 8 rows with trap `` `DependentClausesRS` holds markers (#832) ``.

**Post-state:** One merged row; ratchet asserts `len(rows)==1` and required fragments.

**Result:** PASS (2/2 ratchets via direct invocation; no pytest module on VM)