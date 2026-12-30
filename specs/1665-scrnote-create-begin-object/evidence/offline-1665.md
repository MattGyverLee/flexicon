# Issue #1665 offline evidence

## Command

```
python3 -m pytest -m "not requires_live_project" -q tests/operations/test_issue1665_scrnote_create_begin_object_offline.py
```

## Result

2 passed

## run_mode

`mock` (no live collection)