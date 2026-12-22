# Issue #1303 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements**, not bugs; skipped
- Filed and selected **P3 #1303** (new): `FUNCTION_REFERENCE.md` omits
  `SetStemMsaPos(..., keep_inflection_class=...)` though #573 shipped it on
  `MSAOperations.py`

Untrusted open issues ignored per automation policy. **#984** (upstream-watch bot)
is informational.

## RULING (binding)

1. Expand the existing `SetStemMsaPos` catalog row (signature + **Replaces:**
   text) to document `keep_inflection_class` and tie it to issue #573.
2. Offline ratchet: `tests/test_issue1303_function_reference_msa_setstempos_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1303_function_reference_msa_setstempos_offline.py -m "not requires_live_project" -q`
- Live: N/A