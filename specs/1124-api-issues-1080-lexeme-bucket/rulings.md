# Issue #1124 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1124** (new): `docs/API_ISSUES_CATEGORIZED.md` **#941 / #952**
  section omits **#1080** lexeme-form `begin_per_object_translation_guid_capture`
  before the `copy_properties` shortcut (#1071 parity on hierarchical import).

Untrusted open issues ignored per automation policy. **#1116** / PR **#1117**
covers translation Guid remaps on create paths and `sync_engine` hand-off; do not
duplicate that slice here.

## RULING (binding)

1. Add one bullet under **Issues #941 / #952** documenting lexeme-form import
   calling `begin_per_object_translation_guid_capture` before `copy_properties`
   (#1080, #1071).
2. Offline ratchet: `tests/test_issue1124_api_issues_1080_lexeme_offline.py`
   scoped to the `#941 / #952` section.

**Out of scope:** stale `HierarchicalImporter does not pass ws_map` sentence (#1112);
CompareTo gate docs (#1118); live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1124_api_issues_1080_lexeme_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)