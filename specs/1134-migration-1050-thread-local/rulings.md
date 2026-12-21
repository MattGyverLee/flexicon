# Issue #1134 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1134** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for #1050
  thread-local `GetLastTranslationGuidReplacements` / `TakeLast…` read semantics

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: translation Guid remap reads are thread-local (#1050, 4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 merge-error section, documenting:
   - per-thread buckets on `GetLastTranslationGuidReplacements` / `TakeLastTranslationGuidReplacements`
   - cross-thread reads return `{}`
   - merge consumes remaps via `TakeLast…`; prefer `translation_guid_replacements` on sync results
2. Keep examples integrator-focused (threading + post-merge debugging).
3. Offline ratchet: `tests/test_issue1134_migration_1050_thread_local_offline.py`.

**Out of scope:** Live LCM (docs-only); full `ws_map` / translation-guid compare hand-off owned by
#1114 and siblings.

## Verification plan

- `python -m pytest tests/test_issue1134_migration_1050_thread_local_offline.py -m "not requires_live_project" -q`
- Live: N/A