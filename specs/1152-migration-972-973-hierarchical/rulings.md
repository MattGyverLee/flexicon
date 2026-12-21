# Issue #1152 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1152** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `HierarchicalImporter` source sibling order (#972) and source GUID retention on create (#973)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

**Scope:** Documentation only. No runtime or Operations code changes.

1. Append a 4.14.0 **Behaviour change** section to `docs/MIGRATION_GUIDE.md` describing
   #972: `DependencyGraph.get_import_order` breaks ties in source discovery order so
   sibling senses, subsenses, and examples appear in the same sequence as the source
   project, not sorted by GUID strings.
2. Describe #973: objects the importer creates keep their source GUIDs; a second import
   finds them under `target_by_guid` / `_lookup_in_target` and skips duplicate creation.
   Mention optional ``guid=`` on supported ``Create`` methods for scripts that mirror the
   importer.
3. Add an offline unittest ratchet that asserts the section anchor and key terms on disk.
4. Record evidence under `specs/1152-migration-972-973-hierarchical/evidence/offline-1152.md`.

**Out of scope:** Live LCM verification (docs-only); CHANGELOG or `API_ISSUES` edits;
translation-Guid threads (open PRs cover those).

## Verification plan

- Offline: `python3 -m unittest tests.test_issue1152_migration_972_973_offline -v`
- Live: N/A (`run_mode` not required for docs-only)