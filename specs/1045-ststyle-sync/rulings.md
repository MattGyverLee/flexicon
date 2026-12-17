# Issue #1045 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** `fix/1045-ststyle` from `origin/main`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open labeled **P2/P3** bugs without an open PR: **none** (each has an open PR or is #929 enhancement).
- Selected **P2 #1045** (open, no PR): no `StStyle` factory / sync surface for GramTrans #311 style transfer.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Add **`StStyleOperations`** (`project.StStyles`) with **GetAll**, **FindByName**, **GetSyncableProperties**, **ApplySyncableProperties**, and **CopyFromStyle** (GUID-preserving create via `IStStyleFactory` when the LCM build exposes it, else clear `FP_ParameterError`).
2. **Read:** emit scalar style fields (`Name`, `ShortName`, `Type`, `Context`, `Structure`, `Function`, `UserLevel`, `IsPublishedTextStyle`, `IsFootnoteStyle`, `IsModified`, `IsBuiltIn`) plus **BasedOnGuid** / **NextGuid** reference-atomic GUIDs.
3. **Write:** apply the same keys; resolve **BasedOnGuid** / **NextGuid** on the target project via `Object(guid)` with warn-and-skip on miss.
4. **CopyFromStyle:** create blank style with optional caller **guid**, **clone_properties** from source (includes **Rules**), optional **name** override, add to **StylesOC**.
5. **Out of scope:** built-in style mutation; `ws_map` for `Usage`; routing Scripture `ScrTxtParaOperations` through `StStyles` (follow-up hygiene).

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue1045_ststyle_sync_offline.py -m "not requires_live_project" -q`
- Live: `tests/operations/test_issue1045_ststyle_sync_live.py` with `FLEXLIBS_REQUIRE_LIVE=1` on `target_sandbox` -- **FAIL: unverified** when FieldWorks absent on cloud agent.