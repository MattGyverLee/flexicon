# Issue #1156 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1156 (P3) -- document 4.14.0 `#955` / `#956` / `#957` sync payload shape

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Selected **P3 #1156** (filed this run; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` covering:
   - `#955`: base `ApplySyncableProperties` resolves `*RA` GUID strings
   - `#956`: `LexEntry` `LexemeForm` maps to `LexemeFormOA.Form`
   - `#957`: listed single-string fields use `{ws_id: text}` (plain `str` legacy on apply)
2. Include before/after payload snippets for direct callers (not only merge).
3. **CHANGELOG:** no edit required (Already documents under `[Unreleased]`).
4. Offline ratchet: `tests/test_issue1156_migration_955_957_offline.py`.
5. **Out of scope:** behaviour changes; live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1156_migration_955_957_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)