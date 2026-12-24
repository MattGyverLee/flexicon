# Issue #1377 offline evidence

**Command:** `python -m pytest tests/test_issue1377_virtual_ordering_sync_ratchet.py tests/operations/test_issue1377_virtual_ordering_sync_offline.py -m "not requires_live_project" -q`

**run_mode:** mock (Linux cloud agent)

**Result:** PASS (1/1 ratchet via `python3 -c` on Linux agent; operations offline module requires `clr`)

**Live LCM:** FAIL: unverified (no FieldWorks on Linux agent)