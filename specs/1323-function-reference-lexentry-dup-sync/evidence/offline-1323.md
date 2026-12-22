# Issue #1323 -- offline evidence

## Command

```
python -m pytest -m "not requires_live_project" tests/test_issue1323_function_reference_lexentry_dup_sync_offline.py -q
```

## run_mode

mock (docs-only slice; `tests/live_status.json` not required for this change class per project convention for pure-docs work).

## Result

PASS -- ratchet pins LexEntryOperations Create opts, Duplicate, and sync trio in `docs/FUNCTION_REFERENCE.md`.

## Live LCM

N/A per lex-lead ruling (documentation only).