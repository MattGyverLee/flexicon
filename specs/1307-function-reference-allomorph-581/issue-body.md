## Problem

`docs/FUNCTION_REFERENCE.md` Phase 11 documents `AllomorphOperations` form and morph-type
helpers but omits **navigation** and **required-feature** wrappers that shipped with issue
**#581** (`GetOwningEntry`, `GetRequiredFeatures`, `SetRequiredFeatures`). Integrators only
see the one-hop `GetOwningEntry` pattern documented for `Pronunciations` and miss that
allomorphs must climb via `OwnerOfClass` to the nearest `ILexEntry`. The affix-only
`MsEnvFeaturesOA` contract and the public `MakeFeatStruc` spec round-trip are documented in
code and `CHANGELOG.md` but not in the function catalog.

## Scope (this slice)

- Extend Phase 11 `AllomorphOperations` in `FUNCTION_REFERENCE.md` with:
  - `GetOwningEntry` (`OwnerOfClass` climb, `None` when no owner)
  - #581 note + `GetRequiredFeatures` / `SetRequiredFeatures` (affix allomorphs only;
    stem yields `None` / `FP_ParameterError` on set)
- Offline ratchet test pinning required phrases.

## Out of scope

- Operations code changes, `MIGRATION_GUIDE` / `API_ISSUES` / `CHANGELOG`, live LCM.
- `GetStemName`, inflection-class rows (open slices #1305 / #1285).

Part of documentation hygiene for **#581** (required features and MSA/allomorph recipe ports).