# Issue #1329 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted authors).
- Open **P3** bugs without PR: **none** labeled `bug` (open `bug` list empty).
- Filed and selected **P3 #1329** (new): `FUNCTION_REFERENCE.md` Phase 5
  `MorphRuleOperations` unread stub vs real `project.MorphRules` surface.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Replace the Phase 5 stub with catalog rows for enumeration, create/mutate,
   property accessors, `Duplicate` (#646/#537), and sync trio (#251, #874 Adjacency).
2. Note wrapper return types (#449) and ad hoc prohibition kinds (#923/#935).
3. Offline ratchet: `tests/test_issue1329_function_reference_morphrule_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1329_function_reference_morphrule_offline.py -m "not requires_live_project" -q`
- Live: N/A