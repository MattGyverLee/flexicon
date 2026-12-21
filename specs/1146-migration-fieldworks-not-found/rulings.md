# Issue #1146 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1146** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `FP_FieldWorksNotFoundError`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Added: `FP_FieldWorksNotFoundError` when FieldWorks is missing (4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 `MergeOperations` section, documenting:
   - Subclass of `FP_ProjectError` raised from `FLEXICON_FW_DIR` / registry resolution before a project opens
   - `.path`, `.source`, and remediation text on the exception instance
   - `except FP_ProjectError` still catches it; optional narrower handler for CI/headless setup
2. Before/after examples use top-level `from flexicon import FP_FieldWorksNotFoundError, FLExProject`.
3. Offline ratchet: `tests/test_issue1146_migration_fieldworks_not_found_offline.py`.

**Out of scope:** Live LCM (docs-only); changing where the exception is raised.

## Verification plan

- `python3 -m unittest tests.test_issue1146_migration_fieldworks_not_found_offline -v`
- Live: N/A