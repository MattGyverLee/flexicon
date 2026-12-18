# Issue #1106 -- offline evidence

**Date:** 2026-12-18  
**run_mode:** N/A (docs-only; no live_status.json gate)

## Command

```
python -m pytest tests/test_issue1106_changelog_998_1048_offline.py -m "not requires_live_project" -q
```

## Result

PASS (1 test).

## Notes

Runtime behaviour for #998 and #1048 shipped on `main` via #1025 and #1057;
this change only documents `[Unreleased]` release notes.