# Issue #1395 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** cursor/issue-1395 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open trusted **P2 bugs** without an open PR: **none** until this slice (#1395)
- Filed **#1395** after audit: `WritingSystemOperations.pyi` listed phantom `Find`/`GetName`/`SetName`/`GetGUID`

## RULING (binding)

**In scope:** Align `flexicon/code/System/WritingSystemOperations.pyi` with runtime public methods; offline AST ratchet; minimal `CHANGELOG.md` entry.

**Out of scope:** Runtime behaviour changes; live LCM.

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1395_writing_system_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only per ruling).