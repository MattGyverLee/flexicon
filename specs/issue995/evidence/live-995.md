# Live verification — issue #995 CompareTo GUID-only flag

## Commands

Offline (PASS):

```
python -m pytest tests/operations/test_issue995_example_compareto_offline.py -m "not requires_live_project" -q
```

Live (BLOCKED):

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue995_example_compareto_live.py -m requires_live_project -q -s
```

## `run_mode`

`tests/live_status.json`: `"run_mode": "mock"` (session had no Target `.fwbackup` in this worktree).

## Live blocker

`target_sandbox` failed at setup: no `tests/fixtures/Target*.fwbackup` in worktree clone.

## Pre/post LCM read-back

Not performed — live gate blocked.

## Result

**FAIL: unverified** (offline tests passed; live read-path test file added but not executed on LCM).