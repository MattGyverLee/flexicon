# Issue #1064 -- offline evidence (cron)

**Date:** 2026-12-17

## Command

```
cd <worktree>
PATH="$HOME/.local/bin:$PATH" python3 -m pytest \
  tests/test_issue1064_sync_engine_compare_ws_map_offline.py \
  --noconftest -q
```

## Result

PASS: 3/3 AST ratchet (cloud; no CLR / live LCM).

## Live

FAIL: unverified (no FieldWorks runtime on cloud agent).