# Issue #1045 offline evidence

**Command:**

```bash
python3 -m pytest tests/operations/test_issue1045_ststyle_sync_offline.py -m "not requires_live_project" -q
```

**Environment:** Cursor cloud agent, 2026-12-17.

**tests/live_status.json run_mode:** mock (no FLEx on cloud).

**Result:** PASS 3/3 source ratchet on cloud agent (`--noconftest`; full flexicon import unavailable without `pythonnet`).

**Live:** FAIL: unverified — `FLEXLIBS_REQUIRE_LIVE=1` not run on cloud agent.