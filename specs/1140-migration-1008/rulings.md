# Issue #1140 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync/docs issues each have open PRs)
- Filed and selected **P3 #1140** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for **#1008**
  example translation create-row Guid recovery

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: example translation create rows recover unusable Guids (#1008, 4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the last 4.14.0 section on `main`, documenting:
   - Create vs update: updates match translations this example already owns by Guid (#985); creates with
     malformed, duplicate-in-payload, or project-wide-used Guids are logged and reminted (#1008)
   - Integrators must read `GetLastTranslationGuidReplacements()` / sync `translation_guid_replacements`
     (#1012) instead of assuming payload Guids survive apply or that `FP_ParameterError` escapes
   - Before/after for sync copy payloads that reused a foreign translation Guid
2. Offline ratchet: `tests/test_issue1140_migration_1008_offline.py`.

**Out of scope:** Live LCM (docs-only); re-running #1008 live suite.

## Verification plan

- `python3 -m unittest tests.test_issue1140_migration_1008_offline -v`
- Live: N/A (documentation only)