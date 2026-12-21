# Issue #1138 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1138** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for **#922**
  typed object-or-HVO resolution (`_Resolve`)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: object-or-HVO parameters use `_Resolve` (#922, 4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the last 4.14.0 section on `main`, documenting:
   - Accepted argument forms (LCM object, wrapper, HVO, GUID string / `System.Guid`)
   - Early `FP_ParameterError` on wrong class, unknown key, or invalid value type
   - Before/after for passing a GUID or HVO vs always materializing `project.Object` first
   - `ParagraphOperations.GetOwningText` / `DiscourseOperations.GetOwningText` reject
     `StText` not owned by a `Text` (API rule 5; not breaking)
2. Offline ratchet: `tests/test_issue1138_migration_922_resolve_offline.py`.

**Out of scope:** Live LCM (docs-only); `API_ISSUES` table updates.

## Verification plan

- `python3 -m unittest tests.test_issue1138_migration_922_resolve_offline -v`
- Live: N/A (documentation only)