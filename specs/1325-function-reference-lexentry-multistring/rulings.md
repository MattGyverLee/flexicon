# Issue #1325 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open `enhancement` tickets are feature work, not wrong behavior)
- Open **P3** bugs without an open PR: **none** (no open `bug` labels)
- Filed and selected **P3 #1325** (new): `docs/FUNCTION_REFERENCE.md` omits LexEntry analysis MultiString getters/setters used by sync/variant paths

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Under Phase 2 `LexEntryOperations`, document `Get/SetBibliography`, `Get/SetComment`, `Get/SetLiteralMeaning`, `Get/SetRestrictions`, and `Get/SetSummaryDefinition` with concise **Replaces:** lines and analysis WS default note; cross-ref sync **#251** and variant slices **#1031** / **#1033** / **#1035** where those fields export.
2. Offline ratchet: `tests/test_issue1325_function_reference_lexentry_multistring_offline.py` pins required headings and cross-refs.

**Out of scope:** Live LCM (docs-only); no `CHANGELOG.md` / `MIGRATION_GUIDE.md` edit in this slice.

## Verification plan

- `python -m unittest tests.test_issue1325_function_reference_lexentry_multistring_offline -v`
- Live: N/A