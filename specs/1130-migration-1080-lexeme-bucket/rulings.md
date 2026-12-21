# Issue #1130 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1130** (new): `docs/MIGRATION_GUIDE.md` omits **4.14.0**
  guidance for **#1080** lexeme-form
  `begin_per_object_translation_guid_capture` / translation Guid remap bucket.

Untrusted open issues ignored per automation policy. **#1124** / PR **#1125**
covers the same runtime slice in `API_ISSUES_CATEGORIZED.md`; **#1114** / PR
**#1115** covers general `ws_map` / `translation_guid_replacements` migration
text. This fix documents the lexeme-form import prelude for integrators only.

## RULING (binding)

1. Append a **4.14.0** section to `MIGRATION_GUIDE.md` documenting
   `MergeOperations.begin_per_object_translation_guid_capture` on the
   `HierarchicalImporter` lexeme-form path (#1080, #1071).
2. Explain why integrators must not read stale
   `GetLastUpdateTranslationGuidReplacements()` after a lexeme-form no-op copy.
3. Offline ratchet: `tests/test_issue1130_migration_1080_lexeme_offline.py`
   scoped to the new section heading.

**Out of scope:** API_ISSUES (#1124); live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1130_migration_1080_lexeme_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)