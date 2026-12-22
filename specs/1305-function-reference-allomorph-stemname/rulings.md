# Issue #1305 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements**, not bugs; skipped
- Open documentation slices **#1283–#1303** already have open PRs; skipped
- Filed and selected **P3 #1305** (new): `FUNCTION_REFERENCE.md` omits
  `AllomorphOperations.GetStemName` / `SetStemName` though #580-era wrappers
  shipped on `AllomorphOperations.py`

Untrusted open issues ignored per automation policy. **#984** (upstream-watch bot)
is informational.

## RULING (binding)

1. Extend Phase 11 `AllomorphOperations` in `FUNCTION_REFERENCE.md` with the
   stem-name contract (`StemNameRA` on `IMoStemAllomorph` only) and catalog rows
   for `GetStemName` / `SetStemName`, tied to issue #580.
2. Offline ratchet:
   `tests/test_issue1305_function_reference_allomorph_stemname_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`;
`POSOperations.GetStemNames` catalog rows (follow-on slice).

## Verification plan

- `python3 -m pytest tests/test_issue1305_function_reference_allomorph_stemname_offline.py -m "not requires_live_project" -q`
- Live: N/A