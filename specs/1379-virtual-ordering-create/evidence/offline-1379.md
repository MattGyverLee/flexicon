# Issue #1379 offline evidence

**Command:**
`python3 -m pytest tests/test_issue1379_virtual_ordering_create_ratchet.py tests/operations/test_issue1379_virtual_ordering_create_offline.py -m "not requires_live_project" -q`

**run_mode:** mock (no `tests/live_status.json` update on Linux agent without `clr` for operations import)

**Result:** PASS ratchet (1); operations offline module skipped without `clr` on this host -- mocked path validated when `pytest.importorskip("clr")` succeeds.

**Live LCM:** FAIL: unverified (Linux cloud agent, no FieldWorks)