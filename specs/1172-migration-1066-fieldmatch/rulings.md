# Issue #1172 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1172 (P3) -- MIGRATION_GUIDE omits #1066 `FieldMatchStrategy` `ws_map` forwarding

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (fixed issues have PRs or are closed)
- Filed and selected **P3 #1172** (#1066 behaviour on `main`; trustworthy author cursor)

Untrusted issues (for example **#984** from github-actions) ignored per automation policy.

## RULING (binding)

**Problem:** Callers using custom `FieldMatchStrategy` with `ws_map` on
`SyncEngine.compare` (#1064) may not know compare-level `ws_map` is forwarded
into field matching when the strategy has no map of its own (#1066), distinct
from CompareTo diff filtering (#1074) and merge update gates (#1122).

**Fix:**

1. Append **Behaviour Change: FieldMatchStrategy honours compare `ws_map`
   (issue #1066, 4.14.0)** to `docs/MIGRATION_GUIDE.md` with before/after and
   a `SyncEngine.compare` example using `match_strategy` + `ws_map`.
2. Offline ratchet `tests/test_issue1172_migration_1066_field_match_ws_map_offline.py`
   pinning required fragments.
3. Evidence `specs/1172-migration-1066-fieldmatch/evidence/offline-1172.md`.

**Out of scope:** Live LCM (docs-only); duplicating full **#1114** `ws_map`
primer (sibling pointer only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1172_migration_1066_field_match_ws_map_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (docs-only)