# Issue #1112 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1112** (new): `docs/API_ISSUES_CATEGORIZED.md` **#941 / #952**
  section still claims `HierarchicalImporter` does not pass `ws_map` after **#1063** on `main`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.
**#1110** (CHANGELOG parallel) already has open PR #1111; this slice is API_ISSUES only.

## RULING (binding)

1. In the **Issues #941 / #952** `ws_map` bullet, replace `does not pass one yet` with
   accurate hierarchical import forwarding (#929 / #1062).
2. Offline ratchet: `tests/test_issue1112_api_issues_941_ws_map_offline.py` bans the stale
   substring in that section.

**Out of scope:** `CHANGELOG.md` (#1110 / PR #1111); live LCM (docs-only).

## Verification plan

- `python3 -m unittest tests.test_issue1112_api_issues_941_ws_map_offline -v`
- Live: N/A