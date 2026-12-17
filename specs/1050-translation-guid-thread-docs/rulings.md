# Issue #1050 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1050 (P3) -- document thread-local semantics for
`GetLastTranslationGuidReplacements`

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has open PR #1025)
- Selected **P3 #1050** (MattGyverLee; no open PR)

## RULING (binding)

1. Document in `ExampleOperations.GetLastTranslationGuidReplacements` that
   remap state is **per-thread** (`threading.local`): only the thread that
   ran `ApplySyncableProperties` sees that apply's map; any other thread gets
   `{}`.
2. Same thread-local note on `TakeLastTranslationGuidReplacements`.
3. Note that `flexicon.sync` merge paths call `TakeLast…`, so a direct
   `GetLast…` after merge may be `{}` even when remaps were recorded
   (#1019; already implied; make explicit in `GetLast` docstring).
4. **CHANGELOG:** one-line user-facing note under `[Unreleased]` for the
   cross-thread read contract (#1050). The #1012 Added bullet already
   mentions thread-local for concurrency; this clarifies caller obligation.
5. **Out of scope:** #1051 / #1052 follow-ups; behaviour changes; live LCM
   (docs-only).

## Verification plan

- Offline: existing #1047 thread test + new cross-thread read ratchet
  `tests/operations/test_issue1050_translation_guid_cross_thread_offline.py`
- Live: N/A (documentation only)