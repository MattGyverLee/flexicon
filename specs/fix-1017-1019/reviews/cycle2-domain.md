# Domain Expert Review

**Date:** 2026-12-16  
**Domain:** FLEx / LCM (feature-structure identity, example translations, sync Guid remap)  
**Score:** 94/100  
**Status:** APPROVED  
**PR:** [#1021](https://github.com/MattGyverLee/flexicon/pull/1021) Closes #1017 #1019  
**Commit basis:** live evidence `live-1017.md` / `live-1019.md` (`run_mode: live`, `target_sandbox`)

**MERGE:** **APPROVE with follow-up.** Safe to merge. Remaining #1019 issue-body extras (HierarchicalImporter tests, `live-1012.md` honesty) are coverage/docs, not LCM contract defects.

## Terminology: 24/25
- Correct usage: Pass
- Consistency: Pass
- Standard nomenclature: Pass

**Issues:** none blocking.

- Payload / LCM property is `Guid`; glossary durable identity is **GUID**. Code and evidence use both in the right places (`TranslationsOC` row `Guid`, `Object(Hvo).Guid`).
- `MsFeaturesOA` is the frozen owner property for `MoStemMsa` (`FEATURE_STRUC_OWNER_TABLE`). Test does not invent a synonym (`InflFeatsOA` belongs on `MoInflAffMsa`).
- Remap names (`GetLastTranslationGuidReplacements`, `GetLastUpdateTranslationGuidReplacements`) match the #1012 contract: payload Guid → assigned `ICmTranslation` Guid.

## Conceptual Model: 25/25
- Entities correct: Pass
- Relationships logical: Pass
- Domain rules enforced: Pass

**Issues:** none.

### #1017 — owned `IFsFeatStruc` identity
- `IFsFeatStruc.Guid` is `ICmObject` identity. Unowned factory products are not in the cache; in-memory Guid reads as empty. That is LCM, not a `_CreateWithGuid` product bug.
- Owner is atomic OA: `IMoStemMsa.MsFeaturesOA` owns one `IFsFeatStruc`. Two clash objects need two stems. Second `LexEntry` + `CreateStem` + `MsFeaturesOA = second` is the right hierarchy.
- Identity readback is `Object(second.Hvo).Guid` (same-session HVO) plus `Object(requested)` still resolving to the first object (project-wide Guid uniqueness). Live: requested `a0985990-...0001`; second `40ced528-b7ee-4744-ae24-ddd375a90025`; `Object(requested)` → first.
- Unowned empty-Guid probe from the issue body stays optional P2. Empty Guid until attach is expected; raising it to a product defect would misread LCM.

### #1019 — translation Guid remap lifetime
- `ILexExampleSentence.TranslationsOC` owns `ICmTranslation` (OC). `ICmTranslationFactory.Create(owner, type[, guid])` requires an example owner and a `TranslationTagsOA` type. Clash minting (#1008) preserves uniqueness; remap is the sync author’s view of that mint.
- `project.Examples` is one shared ops instance. “Last apply” must mean the last `ApplySyncableProperties` on that instance, not a leftover clash map. Live: clash on `ex_b` remaps `G_OWNER`; no-clash apply on `ex_c` returns `{}`; `Object(G_CLASH).Owner.Hvo == ex_c.Hvo`.
- Failure clear is domain-correct: a rolled-back transaction must not advertise identities that do not exist.
- SyncEngine must attach remaps to **this** `SyncChange`, not the previous object. Merger `GetLastUpdateTranslationGuidReplacements` is the right grain; cumulative `GetTranslationGuidReplacements` remains the merge/import total. `HierarchicalImporter` already reads the cumulative merger getter (not the stale ops last-apply), so importer tests are coverage, not a missing LCM mapping.

## Workflow Support: 23/25
- Common workflows supported: Pass
- API intuitive: Pass
- Task flow natural: Pass

**Issues (P2, not blockers):**
- After `MergeOperations` records a remap it consumes ops state, so `Examples.GetLastTranslationGuidReplacements()` is `{}` even though remaps occurred. Direct Apply → GetLast still works. Sync authors should read the merger / `SyncChange.details` / `SyncResult`. `GetLast` docstring should say merger consumes the dict.
- Live #1019 proves Apply-level LCM identity, not SyncEngine attach. Engine path is offline. Acceptable: `SyncChange.details` is flexicon wire, not an LCM field.

## User Perspective: 22/25
- Understandable to users: Pass
- Documentation clear: Pass (with follow-up)
- Examples realistic: Pass

**Issues (P2, not blockers):**
- Lexicographers never see translation Guids in FLEx (they see typed Free/Literal text via `TypeRA`). Remap APIs are for sync/import authors; keep them off UI-facing docs.
- CHANGELOG has #1012/#1008, not #1019. Test-only #1017 needs no entry; the stale-map fix deserves a one-line Changed note.
- `live-990.md` pre-state row exists but still lacks the cycle-2 Guid number; `live-1017.md` has it.

## Close claims vs issue text

| Issue | Domain close | Residual |
|-------|----------------|----------|
| #1017 | **Closes** — honest owned Guid readback | Unowned Guid.Empty probe optional |
| #1019 | **Closes P2 bug** — last-apply + per-update merger + engine read | HierarchicalImporter tests, `live-1012.md` honesty, Apply-failure live assert |

## Recommendations
1. Follow-up: HierarchicalImporter remap tests + `live-1012.md` pre-state/text readback (issue #1019 extras).
2. One sentence on `GetLastTranslationGuidReplacements`: merger consume after record.
3. CHANGELOG Changed line for #1019 stale-map.
4. Optional: unowned `_CreateWithGuid` Guid.Empty probe (#1017).
5. Optional: `GetLast` consume helper instead of private-attr poke (QC P1; not domain).

## LCM checks used
- `IMoStemMsa.MsFeaturesOA` → `IFsFeatStruc` (owns_atomic)
- `ILexExampleSentence.TranslationsOC` → `ICmTranslation` (owns_collection)
- `ICmTranslationFactory.Create(ILexExampleSentence, ICmPossibility[, Guid])`
- Glossary: HVO session handle vs GUID durable identity; `Object(hvo_or_guid)`

---
**Reviewed By:** Domain Expert Agent  
**Domain:** FLEx / LCM  
**Merge:** APPROVE with follow-up