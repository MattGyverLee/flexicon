# Issue #1331 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **new #1331** (app/cursor): `FUNCTION_REFERENCE.md` Phase 8/10
  `VariantOperations` stub, wrong legacy method names, and missing sync/type catalog.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Replace Phase 8 stub with a pointer to Phase 10; expand Phase 10 with correct
   `GetType` / component-lexeme names, `Duplicate` (#597), type helpers, and sync trio
   plus type sync pair (#251 / #826 slices).
2. Offline ratchet:
   `tests/test_issue1331_function_reference_variant_catalog_offline.py` (ban
   `GetVariantType` / `GetComponentEntries` / stub text).

**Out of scope:** Operations code; live LCM (docs-only); Phase 8 Allomorph stub.

## Verification plan

- `python3 -m pytest tests/test_issue1331_function_reference_variant_catalog_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)