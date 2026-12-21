# Offline verification -- issue #1160

## Command

```
python -m pytest tests/test_issue1160_migration_collection_membership_offline.py -m "not requires_live_project" -q
```

## Result

```
python3 -m unittest tests.test_issue1160_migration_collection_membership_offline -v
test_migration_guide_documents_collection_membership ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

**PASS**

## Live

N/A per lex-lead ruling (docs-only).

## `tests/live_status.json`

Not applicable (no live gate for this task).