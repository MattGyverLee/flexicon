# Issue #1557 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bf286a2a`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (open P2 items **#1274**–**#1276**,
  **#1548** have open PRs or `ready-for-human`)
- Filed and selected **P3 #1557** (new): `docs/API_ISSUES_CATEGORIZED.md`
  Category 10 omits segment `NotesOS` / `AddNote` (#1278) already on `main`.
  **#1553** / **#1555** cover `FUNCTION_REFERENCE` / `MIGRATION_GUIDE` only.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Extend **Category 10** summary table plus a short **Segment notes** subsection:
   `GetNotes` / `AddNote` / `CreateNote`, `ICmBaseAnnotation.Comment`, `guid=`,
   and contrast with `project.Notes`.
2. Offline ratchet: `tests/test_issue1557_api_issues_segment_notes_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** `CHANGELOG.md` bullet.

**Out of scope:** code changes; live LCM (docs-only).

## Verification plan

- `python3 -m unittest tests.test_issue1557_api_issues_segment_notes_offline -v`
- Live: N/A