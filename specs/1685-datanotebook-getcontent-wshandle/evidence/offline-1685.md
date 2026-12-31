# Issue #1685 offline evidence

**Command:** `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1685_datanotebook_getcontent_wshandle_offline.py`

**run_mode:** offline (no live_status.json update for slice-only offline gate)

**Result:** PASS (3)