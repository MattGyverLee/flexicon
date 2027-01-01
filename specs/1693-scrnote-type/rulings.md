# Issue #1693 -- lex-lead ruling

**Date:** 2026-01-01  
**Branch:** cursor/issue-1693

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1548 `ready-for-human` only)
- **Filed and selected P1 #1693** -- `ScrNoteOperations.Create` ignored `type`;
  `GetType` hardcoded `"note"` (#1691 residual; umbrella #1661)

## RULING (binding)

1. **Scope:** Wire `Create` to `AnnotationTypeRA` via annotation-definition lookup
   (exact name, normalized slug, keyword fallback for documented defaults);
   implement `GetType` as slug from `AnnotationTypeRA.Name`; update `.pyi`, offline
   + live tests; minimal CHANGELOG / FUNCTION_REFERENCE.
2. **Contract:** Unknown `type` at `Create` raises `FP_ParameterError`. `GetType`
   returns `""` when unset.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1693_scrnote_type_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1693_scrnote_type_live.py -m requires_live_project -q`