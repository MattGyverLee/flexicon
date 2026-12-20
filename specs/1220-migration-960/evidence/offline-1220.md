# Issue #1220 -- offline evidence

## Command

```
python -m pytest tests/test_issue1220_migration_960_grammar_classname_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (docs-only; no `tests/live_status.json` update required).

## Result

PASS -- 1 passed in 0.03s (`python3.12 -m pytest ...`, 2026-12-20).

## Notes

Behaviour under documentation is enforced by the existing contract test
`tests/test_grammar_lcm_class_names_contract.py` (#960); this issue only
locks the migration prose.