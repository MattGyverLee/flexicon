# Issue #1608 -- lex-lead ruling

**Date:** 2026-12-29  
**Issue:** #1608 (P2) -- R5 `_ReadRecordContent` extension pins `GetContent` stub

## Triage (cron)

- Open **P0**/**P1** bugs without an open PR: **none**
- Open **P2** without PR: **none** eligible (#1548 `ready-for-human`; #1604/#1606 have open PRs)
- Filed and selected **P2 #1608** (`DataNotebookOperations.GetContent` `-> Any` vs `_ReadRecordContent` `str` contract)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Teach R5 `_shape` that `self._ReadRecordContent(...)` is evidently `str`
   (`_ReadRecordContent` never returns `None`; empty/missing content is `""`).
2. Pin `DataNotebookOperations.GetContent` stub to `-> str` only (no runtime change).
3. Add a minimal `[Unreleased]` **Fixed** CHANGELOG bullet for #1608.

**Out of scope:** `_ReadTsString` (#1606, separate PR), `_NormalizeMultiString` (#1604, in flight), live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)