# Offline verification -- issue #1156

## Command

```
python -m pytest tests/test_issue1156_migration_955_957_offline.py -m "not requires_live_project" -q
```

## Result

```
python3 -m pytest tests/test_issue1156_migration_955_957_offline.py -m "not requires_live_project" -q
.                                                                        [100%]
1 passed in 0.09s
```

**PASS**

## Live

N/A per lex-lead ruling (docs-only).

## `tests/live_status.json`

Not applicable (no live gate for this task).