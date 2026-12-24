# Issue #1389 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** cursor/issue-1389 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open trusted **P2 bugs** without an open PR: **none** until this slice (#1389)
- Filed **#1389** after audit: `CustomFieldOperations.pyi` listed phantom `Find`/`Create`/`Delete`

## RULING (binding)

**In scope:** Align `flexicon/code/System/CustomFieldOperations.pyi` with runtime public methods; offline AST ratchet; minimal `CHANGELOG.md` entry.

**Out of scope:** Runtime behaviour changes; `GetFieldShape` (#1369 / open PR stack); live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1389_custom_field_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only per ruling).