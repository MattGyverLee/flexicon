# Issue #1052 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1052 (P3) -- Harden #1046/#1047 tests and live evidence

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025)
- Selected **#1052** (P3, no PR; sibling follow-up from PR #1049 review)

## RULING (binding)

1. **Live #1046:** Replace the manual `merger._apply_syncable` +
   `_finalize_translation_guid_replacements` shortcut with
   `HierarchicalImporter.import_with_dependencies` on a real second Target
   sandbox as source, `sync_engine` wired, `validate_references=False`.
2. **Assertions:** Drop diagnostic `print` calls; assert exactly one engine
   remap entry, `G_OTHER` on the imported example, and LCM ownership readback
   (same bar as prior evidence).
3. **Live #1047:** Keep the merge `update_object` path; assert stale ops map
   has exactly one entry and merger last-update is `{}` before skip.
4. **Offline #1047:** Add a deterministic `Event`-ordered apply / apply / take
   interleave on real `ExampleOperations` (no `Barrier`). Add merge
   `update_object` stale-discard using real `ExampleOperations`, not only fake
   ops in `flexicon/sync/tests/`.
5. **Evidence:** Refresh `specs/1046-1047-translation-guid-remap/evidence/live-1046-1047.md`
   when live re-runs; on cloud agent record **FAIL: unverified** if no LCM.

**Out of scope:** #1051 hierarchical importer opt-in design (#1046 product surface).

## Verification plan

- Offline: `tests/operations/test_issue1047_translation_guid_thread_offline.py`
  (extended), optional ratchet `tests/operations/test_issue1052_translation_guid_hardening_offline.py`
- Live: `tests/operations/test_issue1046_1047_translation_guid_live.py`
- Evidence: `specs/1046-1047-translation-guid-remap/evidence/live-1046-1047.md`