# Offline verification -- issue #1162

## Command

```
python3 -c "from tests.test_issue1162_migration_826_sync_offline import test_migration_guide_documents_826_sync_field_slice; test_migration_guide_documents_826_sync_field_slice()"
```

(pytest unavailable on this cloud agent; same ratchet as `tests/test_issue1162_migration_826_sync_offline.py`)

## Result

```
[PASS] offline ratchet
```

**PASS**

## Live

N/A per lex-lead ruling (docs-only).

## `tests/live_status.json`

Not applicable (no live gate for this task).