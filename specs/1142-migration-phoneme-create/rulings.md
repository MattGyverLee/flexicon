# Issue #1142 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1142** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `Phonemes.Create()` seeding the first code from `representation`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: `Phonemes.Create()` seeds the first code (4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 `MergeOperations` section, documenting:
   - `Create(representation)` assigns one `CodesOC` entry equal to `representation` (FieldWorks UI parity)
   - `ImportCatalog()` inherits this through `Create()`
   - `Create(x)` then `AddCode(phoneme, x)` duplicates; use `AddCode` for further allophones only
2. Keep examples script-focused (catalog import and manual `Create` + `AddCode` paths).
3. Offline ratchet: `tests/test_issue1142_migration_phoneme_create_offline.py`.

**Out of scope:** Live LCM (docs-only); phoneme CRUD bugs elsewhere.

## Verification plan

- `python -m pytest tests/test_issue1142_migration_phoneme_create_offline.py -m "not requires_live_project" -q`
- Live: N/A