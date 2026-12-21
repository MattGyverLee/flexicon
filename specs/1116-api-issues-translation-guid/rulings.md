# Issue #1116 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1116** (new): `docs/API_ISSUES_CATEGORIZED.md` **#941 / #952**
  section documents `ws_map` only and omits translation Guid remap + importer
  `sync_engine` behaviour already on `main` (#1071, #1078, #1051, #1060).

Untrusted open issues ignored per automation policy. **#1112** (`ws_map` stale
sentence) has open PR #1113; do not duplicate that slice here.

## RULING (binding)

1. Add two bullets under **Issues #941 / #952** for:
   - create-path `translation_guid_replacements` on `SyncChange.details` and
     `SyncEngine` compare forwarding (#1071, #1078, #1012, #1082).
   - optional/shared `sync_engine` on `HierarchicalImporter` and
     `SelectiveImport` (#1046, #1051, #1060).
2. Offline ratchet: `tests/test_issue1116_api_issues_translation_guid_offline.py`
   scoped to the `#941 / #952` section.

**Out of scope:** fixing the stale `does not pass one yet` ws_map sentence (#1112);
live LCM (docs-only).

## Verification plan

- `python3 -m unittest tests.test_issue1116_api_issues_translation_guid_offline -v`
- Live: N/A