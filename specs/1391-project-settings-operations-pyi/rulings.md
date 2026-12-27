# Issue #1391 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** cursor/issue-1391 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open trusted **P2 bugs** without an open PR: **none** until this slice (#1391)
- Filed **#1391** after audit: `ProjectSettingsOperations.pyi` listed phantom generic CRUD/name methods

## RULING (binding)

**In scope:** Align `flexicon/code/System/ProjectSettingsOperations.pyi` with runtime public methods; offline AST ratchet; minimal `CHANGELOG.md` entry.

**Out of scope:** Runtime behaviour changes; live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1391_project_settings_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only per ruling).