# Issue #1098 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1098 (P2) -- homograph `NOT_COPIED` rollup (#1086 apply + #1096 CompareTo gates)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086→#1087, #1096→#1097, changelog #1088–#1094→open PRs)
- Filed and selected **P2 #1098** (single delivery branch for homograph sync alignment on `main`)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. **Variant apply (#1086):** `_merge_skips_not_copied_key` allows `HomographNumber` when `target_ops` is `VariantOperations`; extend `test_merge_ops_apply_syncable`.
2. **LexEntry / generic CompareTo (#1096):** `compareto_has_merge_actionable_differences` ignores `MERGE_NOT_COPIED` except for `VariantOperations`; wire into `DiffEngine` and `update_object`.
3. **CHANGELOG:** one **Fixed** bullet under `[Unreleased]` for #1098 (may subsume #1086/#1096 release-note text).
4. **Tests:** offline unit/AST gates under `flexicon/sync/tests/` and `tests/test_issue1098_*` (or reuse #1086/#1096 modules).

**Out of scope:** LexEntry homograph numbering policy change (#941); live LCM on cloud agent.

## Verification plan

- Offline: `python3 -m unittest tests.test_issue1098_homograph_sync_offline -v` (or split #1086/#1096 unittest modules)
- Offline: `python3 -m unittest discover -s flexicon/sync/tests -p '*homograph*1096*' -v` and `test_merge_ops_apply_syncable`
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)