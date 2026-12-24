# Issue #1417 -- offline evidence

## Command

```
python -m pytest tests/test_issue1417_location_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

## run_mode

N/A (typing-only ratchet; no `tests/live_status.json` session)

## Pre-state

- `LocationOperations.pyi` listed generic CRUD helpers plus phantom `GetGUID` and `__getattr__`.
- Runtime public methods included `GetGuid` (not `GetGUID`) and location workflow helpers omitted from the stub.

## Post-state

- `.pyi` public method name set equals runtime class (27 methods).
- Phantom name `GetGUID` absent from stub.

## Result

PASS (2 tests).

**Live LCM:** N/A (typing-only per lex-lead ruling)