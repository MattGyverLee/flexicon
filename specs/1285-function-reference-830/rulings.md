# Issue #1285 -- lex-lead ruling

**Date:** 2026-12-22  
**Branch:** `cursor/issue-1285` from `origin/main` @ 61ee97f6

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (trusted reporters)
- Open **P2** bugs without an open PR: **none** (open P2 items are enhancements #1274-#1280)
- **#984** (`app/github-actions`) -- ignored per automation policy
- **#1281** / **#1272** / **#1283** have open PRs **#1282** / **#1273** / **#1284**
- **Filed #1285** (P3 documentation): `FUNCTION_REFERENCE.md` Phase 11 omits #830 inflection-class methods

## RULING (binding)

1. Under Phase 11 `### AllomorphOperations`, after the morph-type entries, add:
   - Short **#830** contract: `InflectionClassesRC` on affix forms only; stem via `MSA.SetInflectionClass`
   - Pointer to `MIGRATION_GUIDE.md` #830
   - Method rows: `GetInflectionClasses`, `AddInflectionClass`, `RemoveInflectionClass` with affix/stem behaviour
2. Add `tests/test_issue1285_function_reference_830_offline.py`
3. **Out of scope:** code, `MIGRATION_GUIDE`, `API_ISSUES`, `CHANGELOG`, live LCM

## Verification plan

- Offline: `python -m pytest tests/test_issue1285_function_reference_830_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1285-function-reference-830/evidence/offline-1285.md`