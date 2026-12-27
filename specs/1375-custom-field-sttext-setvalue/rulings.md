# Issue #1375 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** cursor/issue-1375 from origin/main @ 61ee97f6

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2 bugs** without an open PR: **none**
- No eligible open issue without a PR; filed write-path slice **#1375** (umbrella **#1275**)

Untrusted open issues ignored per automation policy.

## RULING (binding)

**In scope:** ``FLExProject.LexiconSetFieldMultiparagraphStText`` and ``CustomFields.SetValue`` for ``CellarPropertyType.OwningAtomic`` multiparagraph ``StText`` (``list[str]``, create owned ``StText`` when absent, replace paragraphs).

**Out of scope:** ``GetValue`` read path (#1371), ``ClearValue`` for OwningAtomic, non-``StText`` OwningAtomic, ``CreateField`` (#1274).

## Verification plan

- Offline: ``python3 -m pytest tests/operations/test_issue1375_custom_field_sttext_offline.py -m "not requires_live_project" -q``
- Live: ``FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1375_custom_field_sttext_live.py -m requires_live_project -q`` when FieldWorks present; else **FAIL: unverified** on cloud Linux.