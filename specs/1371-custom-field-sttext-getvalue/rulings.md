# Issue #1371 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** cursor/issue-1371 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2 bugs** without an open PR: **none** (P2 items are enhancements #1274-#1280)
- Picked **P2 enhancement #1275** without an open PR; filed read-path slice **#1371** (umbrella **#1275**)

Untrusted open issues ignored per automation policy.

## RULING (binding)

**In scope:** Extend ``FLExProject.GetCustomFieldValue`` for ``CellarPropertyType.OwningAtomic`` values whose owned object exposes ``ParagraphsOS`` (multiparagraph ``StText``). Return ``list[str]``. Document on ``CustomFields.GetValue``.

**Out of scope:** ``SetValue`` / create-when-absent (#1275), non-``StText`` OwningAtomic kinds, GramTrans deletions.

## Verification plan

- Offline: ``python3 -m pytest tests/operations/test_issue1371_custom_field_sttext_offline.py -m "not requires_live_project" -q``
- Live: ``FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1371_custom_field_sttext_live.py -m requires_live_project -q`` when FieldWorks present; else **FAIL: unverified** on cloud Linux.