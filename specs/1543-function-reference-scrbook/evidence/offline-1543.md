# Issue #1543 -- offline evidence

**Date:** 2026-12-28  
**Command:**

```text
python3 -m pytest tests/test_issue1543_function_reference_scrbook_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no `FLEXLIBS_REQUIRE_LIVE`; docs-only slice)

**Pre-state:** No `### ScrBookOperations` section in `docs/FUNCTION_REFERENCE.md`.

**Post-state:** Section present; ratchet pins required catalog fragments.

**Result:** PASS — 1 passed in 0.18s.