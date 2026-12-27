# Issue #1289 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2** bugs without an open PR: **none**
- Filed and selected **P3 #1289** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits `SetInflAffMsaSlots` / `GetInflAffMsaSlots` / `SetDerivAffMsaPos` while
  `MIGRATION_GUIDE.md` (#542) cites `SetInflAffMsaSlots`.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Append three catalog entries under `### MSAOperations` after `SetStemMsaPos`,
   matching existing **Replaces:** style (`SlotsRC`, deriv POS refs).
2. Offline ratchet: `tests/test_issue1289_function_reference_msa_slots_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1289_function_reference_msa_slots_offline.py -m "not requires_live_project" -q`
- Live: N/A