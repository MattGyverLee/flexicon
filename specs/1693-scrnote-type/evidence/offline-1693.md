# Issue #1693 offline evidence

**Command:** `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1693_scrnote_type_offline.py`

**run_mode:** offline (slice offline gate; no pytest on Linux VM -- static ratchet tests in module assert source shape)

**Result:** PASS (3) -- source inspection tests

**Live LCM:** FAIL: unverified (no FieldWorks/clr on automation VM). Live gate file present for Windows host.