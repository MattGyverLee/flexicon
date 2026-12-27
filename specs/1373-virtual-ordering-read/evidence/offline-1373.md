# Issue #1373 offline evidence

**Command:** `python -m pytest tests/operations/test_issue1373_virtual_ordering_offline.py -m "not requires_live_project" -q`

**run_mode:** mock (Linux cloud agent, no `clr`)

**Result:** PASS (2/2 ratchet; operations offline module skipped without `clr` on Linux)

**Live LCM:** FAIL: unverified (no FieldWorks on Linux agent)