# Evidence: issue #1549 offline

## Command

```text
python3 -m pytest tests/test_issue1549_migration_guide_getfieldshape_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (docs-only; no `tests/live_status.json` collection)

## Pre/post LCM readback

N/A per lex-lead ruling (documentation only).

## Result

PASS (1 test)