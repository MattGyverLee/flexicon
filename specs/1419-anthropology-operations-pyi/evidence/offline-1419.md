# Issue #1419 -- offline evidence

## Command

```
python -m pytest tests/test_issue1419_anthropology_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

## run_mode

N/A (typing-only ratchet; no `tests/live_status.json` session)

## Pre-state

- `AnthropologyOperations.pyi` listed generic CRUD helpers plus phantom `GetGUID` and `__getattr__`.
- Runtime public methods included `GetGuid` (not `GetGUID`) and anthropology workflow helpers omitted from the stub.

## Post-state

- `.pyi` public method name set equals runtime class (36 methods).
- Phantom name `GetGUID` absent from stub.

## Result

PASS (2 tests).

**Live LCM:** N/A (typing-only per lex-lead ruling)