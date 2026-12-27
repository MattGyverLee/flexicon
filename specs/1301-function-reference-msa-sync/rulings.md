# Issue #1301 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements**, not bugs; skipped
- Filed and selected **P3 #1301** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits `GetSyncableProperties` / `ApplySyncableProperties` though #251 shipped them

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Append one combined sync catalog entry under `### MSAOperations` after
   `SetStemMsaPos`, matching the `Phonemes` / `NaturalClasses` **Replaces:** style.
2. Offline ratchet: `tests/test_issue1301_function_reference_msa_sync_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1301_function_reference_msa_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A