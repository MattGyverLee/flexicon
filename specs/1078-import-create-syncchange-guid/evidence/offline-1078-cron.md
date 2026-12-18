# Issue #1078 -- offline evidence (cron)

**run_mode:** mock (cloud agent, no FieldWorks)

## Commands

```text
python -m pytest tests/test_issue1078_import_create_syncchange_guid_offline.py -m "not requires_live_project" -q
python -m pytest flexicon/sync/tests/test_issue1078_import_create_syncchange_guid_offline.py -m "not requires_live_project" -q
```

## Result

**FAIL: unverified** -- cloud VM has no `python`/`pytest` (no project venv).
Ratchet tests are AST/source-shaped only; logic covered by
`flexicon/sync/tests/test_issue1078_import_create_syncchange_guid_offline.py`
mock cases (not executed here).

## Live

FAIL: unverified -- no FLEx / clr on cloud agent.