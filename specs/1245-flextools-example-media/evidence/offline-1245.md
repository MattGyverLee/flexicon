# Issue #1245 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1245_flextools_example_media_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (no FLEx; docs ratchet only)

**Pre-state:** `docs/FLEXTOOLSMCP_WRITE_CONTRACT.md` listed
`ExampleOperations.AddMediaFile` → `Media.CopyToProject` as an active
wrapper-calls-wrapper pair (stale after #831).

**Post-state:** section lists **two** pairs; AddMediaFile pair removed; #831
withdrawal note present; ratchet forbids revived `AddMediaFile` →
`CopyToProject` teaching text.

**Result:** PASS — 1 passed in 0.03s (`pytest -m "not requires_live_project"`)