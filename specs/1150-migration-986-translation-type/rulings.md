# Issue #1150 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1150** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `ExampleOperations.ApplySyncableProperties` translation type / untyped-row behaviour (#986)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

**Scope:** Documentation only. No runtime or Operations code changes.

1. Append a 4.14.0 **Behaviour change** section to `docs/MIGRATION_GUIDE.md` describing
   #986: untyped translations are applied; default path matches types by name/abbrev or
   keeps text without a type with a warning; ``strict_translation_types=True`` raises
   ``FP_ParameterError`` when a type cannot be resolved; planning rejects before write.
2. Include before/after snippets aligned with `CHANGELOG.md` and
   `ExampleOperations.ApplySyncableProperties` docstring (not the pre-fix silent-drop
   behaviour).
3. Add an offline unittest ratchet that asserts the section anchor and key terms on disk.
4. Record evidence under `specs/1150-migration-986-translation-type/evidence/offline-1150.md`.

**Out of scope:** Live LCM verification (docs-only); widening to #994 API surface beyond
what #986 migration needs; CHANGELOG or `API_ISSUES` edits (other open PRs cover those).

## Verification plan

- Offline: `python -m unittest tests.test_issue1150_migration_986_translation_type_offline -v`
- Live: N/A (`run_mode` not required for docs-only)