# Issue #1385 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** cursor/issue-1385 from origin/main + stacked `cursor/issue-1375`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2 bugs** without an open PR: **none** (filed **#1385** after audit)
- Stacked write path **#1375** (PR #1376) exposes SetValue for OwningAtomic StText;
  **ClearValue** still called `LexiconClearField`, which rejects OwningAtomic →
  **FP_ParameterError** (wrong behavior vs `SetValue(..., [])`).

Untrusted open issues ignored per automation policy.

## RULING (binding)

**In scope:** `CustomFields.ClearValue` routes `CellarPropertyType.OwningAtomic`
multiparagraph StText clears through existing
`LexiconSetFieldMultiparagraphStText(..., [], ws_handle)` (#1375); offline
ratchet + live gate.

**Out of scope:** `GetValue` (#1371), per-paragraph partial clear,
`CreateField` (#1274), `FUNCTION_REFERENCE` catalog (#251).

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue1385_custom_field_sttext_clear_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1385_custom_field_sttext_clear_live.py -m requires_live_project -q` when FieldWorks present; else **FAIL: unverified** on cloud Linux.