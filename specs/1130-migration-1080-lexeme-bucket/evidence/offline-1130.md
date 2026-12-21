# Issue #1130 -- offline evidence

**Date:** 2026-12-19  
**run_mode:** N/A (documentation only; no live session)

## Command

```
cd .worktrees/fix-1130-migration-1080-lexeme-bucket
python -m pytest tests/test_issue1130_migration_1080_lexeme_offline.py -m "not requires_live_project" -q
```

## Result

PASS (1 test).

## Pre-state

`docs/MIGRATION_GUIDE.md` ended at issue #954 merge-error migration with no
#1080 lexeme-form `begin_per_object_translation_guid_capture` guidance.

## Post-state

New section **Behaviour change: lexeme-form import translation Guid bucket (4.14.0)**
documents the prelude (#1080, #1071) and compare hand-off with a payload example.