# Issue #1287 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1287** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits `GetInflectionClass` / `SetInflectionClass` (#573), the stem path cited in
  #830 docs elsewhere.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Append two catalog entries under `### MSAOperations` after `SetStemMsaPos`,
   matching existing **Replaces:** style and #573/#830 semantics (read returns
   `None` for non-stem MSAs; set validates POS parent chain).
2. Offline ratchet: `tests/test_issue1287_function_reference_msa_830_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1287_function_reference_msa_830_offline.py -m "not requires_live_project" -q`
- Live: N/A