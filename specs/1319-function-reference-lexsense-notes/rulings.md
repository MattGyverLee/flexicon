# Issue #1319 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **P3 #1319** (new): `FUNCTION_REFERENCE.md` omits LexSense
  multilingual note getters/setters, ITsString metadata (#43), and recursive
  `GetAll` / `GetSubsenses` / `GetDefinitionOrGloss` rows.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Under Phase 7 **LexSenseOperations**, document `GetDefinitionOrGloss`; expand
   `GetAll` and `GetSubsenses` with `recursive`; add Bibliography through
   Restrictions multilingual pairs; document `Source` / `ScientificName` /
   `ImportResidue` ITsString semantics (#43, #41 vernacular default on scientific
   name set).
2. Offline ratchet:
   `tests/test_issue1319_function_reference_lexsense_notes_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python3 -m pytest tests/test_issue1319_function_reference_lexsense_notes_offline.py -m "not requires_live_project" -q`
- Live: N/A