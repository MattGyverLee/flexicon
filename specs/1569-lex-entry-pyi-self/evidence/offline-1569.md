# Offline evidence: #1569 LexEntryOperations.pyi self parameters

## Command

```bash
python3 -m pytest tests/test_issue1569_lex_entry_operations_pyi_self_ratchet.py -m "not requires_live_project" -q
```

## run_mode

N/A (typing-only slice; session `tests/live_status.json` not required).

## Pre-state

- `LexEntryOperations.pyi`: 65 public methods with no `self` first parameter.

## Post-state

- `LexEntryOperations.pyi`: 65 public methods; AST first arg `self` on each.
- Ratchet: public method name set unchanged vs `LexEntryOperations.py`.

## Result

**PASS** — `2 passed in 0.14s` (2026-12-28 cron).