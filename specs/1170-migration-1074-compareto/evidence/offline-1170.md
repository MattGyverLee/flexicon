# Offline verification -- issue #1170

## Command

```bash
python3 -c "from tests.test_issue1170_migration_1074_compareto_ws_map_offline import test_migration_guide_documents_1074_compareto_ws_map; test_migration_guide_documents_1074_compareto_ws_map()"
```

## run_mode

N/A (docs-only; no `tests/live_status.json` gate).

## Result

PASS (ratchet fragments present in `docs/MIGRATION_GUIDE.md`).

## Live LCM

N/A per lex-lead ruling (documentation only).