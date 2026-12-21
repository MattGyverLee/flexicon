# Issue #1096 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1096 (P2) -- LexEntry `HomographNumber` CompareTo drift never clears sync MODIFIED (#941)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 has open PR #1087; changelog #1088-#1094 have open PRs)
- Filed and selected **P2 #1096** (CompareTo gate ignores `NOT_COPIED` keys except on Variant apply path)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Add `compareto_has_merge_actionable_differences(differences, target_ops)` in `flexicon/code/Shared/compare_to.py` that extends #1082 logic: drop `guid_only_keys` **and** `NOT_COPIED` keys from the substantive set, **except** when `target_ops.__class__.__name__ == "VariantOperations"` (homograph must remain actionable for #1037 / #1086 apply).
2. `DiffEngine._compare_objects` uses the new helper instead of bare `compareto_has_substantive_differences` when `target_ops` is available.
3. `MergeOperations.update_object` uses the same helper before calling `copy_properties`.
4. Re-export / use the existing `NOT_COPIED` set from `merge_ops` without a circular import: duplicate the frozenset constant in `compare_to.py` as `MERGE_NOT_COPIED` with a one-line comment pointing at `merge_ops.NOT_COPIED` (#941).

**Out of scope:** Changing Variant merge apply (#1086 / PR #1087); live LCM on cloud agent.

## Verification plan

- Offline: `flexicon/sync/tests/test_diff_lexentry_homograph_not_modified_1096.py`
- Offline: `flexicon/sync/tests/test_merge_ops_lexentry_homograph_compare_1096.py`
- Offline: `python3 -m unittest tests.test_issue1096_lexentry_homograph_compare_offline -v`
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)