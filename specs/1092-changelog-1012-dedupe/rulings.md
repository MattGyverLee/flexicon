# Issue #1092 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1092 (P3) -- `[Unreleased]` #1012 Added bullet duplicated merge paragraphs

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 has open PR #1087)
- Open **P3** without PR: **none** before this run (#984 upstream-watch ignored: untrusted author)
- Filed and selected **P3 #1092** (CHANGELOG hygiene on `main`)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Deduplicate the `[Unreleased]` **Added** bullet for **#1012** in `CHANGELOG.md`:
   keep one prose block that mentions each related issue once (#1008, #1012,
   #1019, #1046, #1047, #1050, #1051, #1060).
2. Remove the orphaned fragment starting with ``payload ``Guid`` to the identity
   LCM assigned`` and the repeated `HierarchicalImporter` / `update_object` / remap
   sentences.
3. Offline AST ratchet: `tests/test_issue1092_changelog_1012_dedupe_offline.py`
   asserts the unreleased #1012 bullet is present once (no duplicate substrings)
   and still cites #1060 / `SelectiveImport`.

**Out of scope:** Runtime code; live LCM (docs-only).

## Verification plan

- Offline: `python3 -m unittest tests.test_issue1092_changelog_1012_dedupe_offline -v`
- Live: N/A per lex-lead ruling (docs-only)