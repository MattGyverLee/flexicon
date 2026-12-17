# Issue #929 -- live verification (#929 HierarchicalImporter ws_map)

**Date:** 2026-12-17  
**Command:** Not run on cloud agent (no FieldWorks / LCM on VM).

**run_mode:** mock (from `tests/live_status.json` after offline-only run)

**Ruling:** Plumbing-only change; behaviour is covered by existing
`MergeOperations.copy_properties` / `create_object` live suites when those run
on a FieldWorks host. This cron run verified offline ratchet only.

**Result:** FAIL: unverified (live) / PASS: offline ratchet