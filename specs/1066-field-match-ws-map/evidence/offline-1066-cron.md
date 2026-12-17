# Issue #1066 -- offline evidence (cron)

**Date:** 2026-12-17

## Command

```
cd .worktrees/fix-1066-field-match-ws-map
PATH="$HOME/.local/bin:$PATH" python3 -m pytest \
  tests/test_issue1066_field_match_ws_map_offline.py \
  --noconftest -q
```

## Result

PASS: 5/5 AST ratchet (cloud; no CLR / live LCM).

## Mock unit (flexicon import)

```
python3 -m pytest flexicon/sync/tests/test_issue1066_field_match_ws_map_offline.py -q
```

Skipped or failed on cloud without pythonnet -- not gated for this cron slice.

## Live

FAIL: unverified (no FieldWorks runtime on cloud agent).