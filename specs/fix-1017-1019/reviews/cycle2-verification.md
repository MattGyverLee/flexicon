# Verification Report -- PR 1021 cycle 2

**Verdict:** #1017 **PASS**. #1019 **PASS** (write-path Apply live; merger/engine offline). **MERGE APPROVE**.

**Live run:** yes | **run_mode:** live (`tests/live_status.json`) | **Project:** target_sandbox

## Answers (lex-lead questions)

1. **Does live-1019 prove merger/engine fix?** **No** — it proves `ApplySyncableProperties` on shared `project.Examples` clears remap after a no-clash apply (LCM readback on `G_CLASH` owner). Merger consume + `SyncEngine` reading `GetLastUpdateTranslationGuidReplacements` remain covered by `flexicon/sync/tests/test_merge_ops_translation_guid_remap.py` and `test_merge_ops_apply_syncable.py` (offline).

2. **HierarchicalImporter / live-1012 blocker?** **No** — follow-up; core stale-attach on sync record path is in product + offline tests.

3. **#1017 sufficient?** **Yes** — attach on second stem + `Object(Hvo).Guid` non-zero and not requested. Unowned empty-GUID check deferred (P2 optional).

## Evidence cited

- `specs/fix-1017-1019/evidence/live-1017.md`, `live-1019.md`
- Command: 3 passed (`test_issue990_create_with_guid_live.py`, `test_issue1019_translation_guid_stale_live.py`)

## P0 blockers

None.