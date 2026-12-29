# Issue #1624 -- offline evidence

## Command

```
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## `tests/test_results.json` run_mode

`offline` (no `requires_live_project` collection in this module).

## Pre-state (stub heads)

- `MediaOperations.GetInternalPath` / `GetExternalPath`: `Optional[str]`
- `POSOperations.GetCatalogSourceId`: `Optional[str]`
- `ScrDraftOperations.GetDescription`: `Optional[str]`

## Post-state (stub heads)

- All five rows above: `str`

## Result

**PASS** -- 1590 passed (ratchet module only).