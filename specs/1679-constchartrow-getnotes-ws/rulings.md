# Issue #1679 -- lex-lead ruling

**Date:** 2026-12-30  
**HEAD:** `main` @ `1db772cb`

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1657--#1677 have open PRs; #1548 ready-for-human)
- Self-filed **P2 #1679**: `ConstChartRowOperations.GetNotes` ignores `ws` for bare `ITsString` `Notes` (#290 sibling to #1677 `GetLabel`)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Mirror #1677 / #1675 contract: resolve `ws` with `__WSHandle(ws)`; return text only when the single run WS matches; else `""`.
2. Offline ratchet: `tests/operations/test_issue1679_constchartrow_getnotes_ws_offline.py`.
3. Live smoke: `tests/operations/test_issue1679_constchartrow_getnotes_ws_live.py` on Target sandbox.
4. Minimal `[Unreleased]` `CHANGELOG.md` and `FUNCTION_REFERENCE.md` entries.

**Out of scope:** `GetLabel` (#1677, open PR #1678); `MIGRATION_GUIDE` (non-breaking semantics fix).

## Verification plan

- `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1679_constchartrow_getnotes_ws_offline.py`
- `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1679_constchartrow_getnotes_ws_live.py -m requires_live_project -q`