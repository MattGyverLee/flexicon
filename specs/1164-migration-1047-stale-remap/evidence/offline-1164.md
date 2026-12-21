# Offline verification -- issue #1164

## Command

```
python -m pytest tests/test_issue1164_migration_1047_stale_remap_offline.py -m "not requires_live_project" -q
```

Fallback when pytest collection is heavy:

```
python3 -c "from tests.test_issue1164_migration_1047_stale_remap_offline import test_migration_guide_documents_1047_stale_remap_discard; test_migration_guide_documents_1047_stale_remap_discard()"
```

## Result

Run on 2026-12-19 in worktree `fix/1164-migration-1047-stale-remap`.

**PASS** (offline ratchet)

## Live

N/A per lex-lead ruling (docs-only).

## `tests/live_status.json`

Not applicable (no live gate for this task).