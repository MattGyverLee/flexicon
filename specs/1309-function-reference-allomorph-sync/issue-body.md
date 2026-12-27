## Problem

`docs/FUNCTION_REFERENCE.md` Phase 11 documents `AllomorphOperations` form and morph-type
helpers but omits the **sync-engine trio** shipped with issue **#251**:
`GetSyncableProperties`, `ApplySyncableProperties`, and `CompareTo`. Integrators wiring
cross-project allomorph diff/sync therefore have no catalog entry for the `Form` /
`IsAbstract` / `MorphTypeRA` export shape or the affix-only `MsEnvFeatures` /
`MsEnvFeaturesGuid` key-pair on `MoAffixAllomorph` (stem allomorphs emit neither).

## Scope (this slice)

- Extend Phase 11 `AllomorphOperations` in `FUNCTION_REFERENCE.md` with a combined sync
  entry (same style as `Phonemes` / `MSAOperations` #1301) covering #251 behaviour and
  `CompareTo` pairing.
- Offline ratchet test pinning required phrases.

## Out of scope

- Operations code changes, `MIGRATION_GUIDE` / `API_ISSUES` / `CHANGELOG`, live LCM.
- Inflection-class, stem-name, required-features rows (open slices #1285 / #1305 / #1307).

Part of documentation hygiene for **#251** (feature-structure sync gap; allomorph MsEnvFeaturesOA).