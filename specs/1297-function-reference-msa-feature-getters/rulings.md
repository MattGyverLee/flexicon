# Issue #1297 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted `ready-for-agent` items are enhancements)
- Filed and selected **P3 #1297** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits feature-structure getters (#544).

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add five catalog entries after `SetStemMsaPos` with **Replaces:** wording for
   `MsFeaturesOA` / `InflFeatsOA` / `FromMsFeaturesOA` / `ToMsFeaturesOA`,
   `MakeFeatStruc` round-trip shape, deriv `slot=` requirement, and
   `MoUnclassifiedAffixMsa` returning `None`.
2. Offline ratchet:
   `tests/test_issue1297_function_reference_msa_feature_getters_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1297_function_reference_msa_feature_getters_offline.py -m "not requires_live_project" -q`
- Live: N/A