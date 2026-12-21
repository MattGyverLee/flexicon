# Issue #1118 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1118 (P3) -- API_ISSUES #941 omits update_object CompareTo gates

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph items have open PRs)
- Selected **new P3 #1118** (app/cursor; no open PR)

## RULING (binding)

1. Extend `docs/API_ISSUES_CATEGORIZED.md` **Issues #941 / #952** with one bullet
   documenting `MergeOperations.update_object` CompareTo filtering:
   `ws_map` re-filter (#1076 / #1074), `translation_guid_replacements` for
   `TranslationsOC` (#1084), and `guid_only_keys` suppression (#1082).
2. Do not rewrite the #939 / #949 read-path paragraph here (#1108 has an open PR).
3. Do not fix the HierarchicalImporter `ws_map` stale sentence here (#1112 has an
   open PR).
4. **Out of scope:** behaviour changes; live LCM (docs-only).

## Verification plan

- Offline: `tests/test_issue1118_api_issues_compareto_gates_offline.py`
- Live: N/A (documentation only)