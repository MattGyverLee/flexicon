# Issue #1291 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements**, not bugs; skipped
- Filed and selected **P3 #1291** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits `GetLongName` / `GetMSAType` though #575 shipped them on `MSAOperations.py`

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Append two catalog entries under `### MSAOperations` after `SetStemMsaPos`,
   matching existing **Replaces:** style.
2. Offline ratchet: `tests/test_issue1291_function_reference_msa_longname_type_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1291_function_reference_msa_longname_type_offline.py -m "not requires_live_project" -q`
- Live: N/A