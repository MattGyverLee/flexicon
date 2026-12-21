# Issue #1162 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`  
**Issue:** #1162 (P3) -- document 4.14.0 #826 grammar/entry-type sync slice (#872-#882)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph issues have open PRs)
- Open **P3** bugs without an open PR: **none** trusted until this run (#984 upstream-watch ignored)
- Filed and selected **P3 #1162** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Change** section to `docs/MIGRATION_GUIDE.md` for the #826 completion slice (#872-#882): additive `GetSyncableProperties` / `ApplySyncableProperties` keys on grammar rules, ad hoc prohibitions, phonological features, and `VariantOperations.GetTypeSyncableProperties` entry types.
2. Call out the integrator impact: first compare after upgrade may report new fields; golden tests keyed on exact dict shape need updating.
3. Cross-reference sibling **#1104** / `CHANGELOG` `[Unreleased]` bullet; do not duplicate the six-issue CHANGELOG prose verbatim.
4. Offline ratchet: `tests/test_issue1162_migration_826_sync_offline.py` pins required fragments in the migration section.

**Out of scope:** Live LCM (docs-only); CHANGELOG text (owned by #1104 / PR #1105).

## Verification plan

- `python -m pytest tests/test_issue1162_migration_826_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A