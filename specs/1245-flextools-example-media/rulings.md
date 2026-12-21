# Issue #1245 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1245-flextools-example-media` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** labeled bugs without an open PR: **none**
- Open **P3** without an open PR: **#1245** (filed this run — FLEXTOOLSMCP stale
  `AddMediaFile` nesting pair after #831 withdrawal)

All other trusted open bugs already have open PRs on branch heads. Issue #984
(upstream-watch, `app/github-actions`) ignored per automation policy.

## RULING (binding)

1. **Scope:** `docs/FLEXTOOLSMCP_WRITE_CONTRACT.md` only. Do not change write
   paths, decorators, or `ExampleOperations` behaviour.
2. Remove the obsolete `ExampleOperations.AddMediaFile` → `Media.CopyToProject`
   bullet; change the section heading count from three pairs to **two**.
3. Add one short #831 withdrawal note so future editors know why the pair left.
4. Offline ratchet: the contract must not again cite `AddMediaFile` as calling
   `CopyToProject`; it must mention #831 withdrawal in this section.

**Out of scope:** withdrawal message text in `_EXAMPLE_MEDIA_WITHDRAWN` (#1241
open PR), `MIGRATION_GUIDE` / `CHANGELOG` 4.14.0 helper promises (other open PRs).

## Verification plan

- Offline: `python -m pytest tests/test_issue1245_flextools_example_media_ratchet.py -m "not requires_live_project" -q`
- Live: **N/A** (docs only). Report `live: N/A`, not PASS.