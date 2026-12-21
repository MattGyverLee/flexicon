# Issue #1122 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted sync defects have open PRs)
- Filed and selected **P3 #1122** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0
  **merge apply** notes for `MergeOperations.update_object` CompareTo gates
  (**#1076**, **#1084**, **#1082**)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.
PR **#1115** (**#1114**) covers ws_map / remap hand-off; this slice is the
**update_object** reconciliation table only.

## RULING (binding)

1. Append **Behaviour change: `MergeOperations.update_object` CompareTo gates (4.14.0)**
   at the end of `docs/MIGRATION_GUIDE.md` with a table tying #1076 / #1084 /
   #1082 to caller keywords (`ws_map`, `translation_guid_replacements`,
   `guid_only_keys`) and before/after `SyncEngine.sync` examples.
2. Offline ratchet: `tests/test_issue1122_migration_compareto_gates_offline.py`
   requires the section anchor and issue references.

**Out of scope:** `CHANGELOG.md` (cron slices #1088–#1094); `API_ISSUES`
(#1118 PR); live LCM (docs-only).

## Verification plan

- `python3 -m unittest tests.test_issue1122_migration_compareto_gates_offline -v`
- Live: N/A