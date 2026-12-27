# Issue #1299 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (open `bug` label count: 0)
- Filed and selected **P3 #1299** (new): `FUNCTION_REFERENCE` **MSAOperations** omits
  `GetOwningEntry` (#581) and `ChangeAffixVariant` (#449 / #206 follow-up) documented in
  `CHANGELOG.md` and `MIGRATION_GUIDE.md`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy. Parallel MSA catalog slices (#1287–#1297) each carry open PRs; this
slice is disjoint.

## RULING (binding)

1. Add catalog rows for `project.MSA.GetOwningEntry` and `project.MSA.ChangeAffixVariant`
   under **MSAOperations** with **Replaces:** lines aligned to `MSAOperations.py`
   docstrings.
2. Offline ratchet: `tests/test_issue1299_function_reference_msa_owning_change_ratchet.py`.

**Out of scope:** Live LCM (docs-only); no `CHANGELOG.md` / `MIGRATION_GUIDE.md` edits
(this slice closes the catalog gap only).

## Verification plan

- `python -m pytest tests/test_issue1299_function_reference_msa_owning_change_ratchet.py -m "not requires_live_project" -q`
- Live: N/A