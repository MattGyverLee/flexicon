# Issue #998 live verification evidence

**Command (offline gate):**
```
python -m pytest -m "not requires_live_project" -q
python -m pytest tests/operations/test_issue998_feature_spec_guid_offline.py -m "not requires_live_project" -q
FLEXLIBS_REQUIRE_LIVE=1
python -m pytest tests/operations/test_issue998_feature_spec_guid_live.py -m requires_live_project -q
```

**run_mode:** `mock` (cloud agent; no `clr` / FieldWorks on this VM)

**Pre-state:** N/A (write-path not executed live)

**Post-state:** N/A

**Result:** FAIL: unverified — live LCM write/readback not performed on this host.

**2026-12-17 cron:** Rebased `fix/998-feature-spec-guid` onto `main` @ 1108d1cb (`#1053`); cherry-pick clean. Offline pytest blocked on cloud (no `clr`); source implements `_ParseC4ClosedSpecValue` + `SpecGuid` on `_GetFeatureStruc` / `_ApplyFeatureStrucSpecMap`.