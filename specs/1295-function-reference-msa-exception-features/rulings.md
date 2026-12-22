# Issue #1295 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted `ready-for-agent` items are enhancements)
- Filed and selected **P3 #1295** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits exception-feature getters/writers (#574).

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add three catalog entries after `SetStemMsaPos` with **Replaces:** wording for
   `ProdRestrictRC` / `FromProdRestrictRC` / `ToProdRestrictRC` and
   `MorphologicalDataOA.ProdRestrictOA`, plus the Restrictions-multistring
   distinction from #574.
2. Offline ratchet:
   `tests/test_issue1295_function_reference_msa_exception_features_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1295_function_reference_msa_exception_features_offline.py -m "not requires_live_project" -q`
- Live: N/A