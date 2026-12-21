# Issue #1108 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1108** (new): `docs/API_ISSUES_CATEGORIZED.md` still claims
  #949 read/compare WS gap is unfixed after **#976** on `main`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Under **Issues #939 / #928**, replace the stale "Related, not fixed here"
   paragraph with an accurate **#949** status: fixed (#976); cite ws_map follow-ons
   (#1064, #1066, #1074, #1076) without duplicating `CHANGELOG.md`.
2. Offline ratchet: `tests/test_issue1108_api_issues_949_stale_offline.py` bans the
   exact stale substring.

**Out of scope:** Live LCM (docs-only); no `CHANGELOG.md` edit in this slice.

## Verification plan

- `python -m unittest tests.test_issue1108_api_issues_949_stale_offline -v`
- Live: N/A