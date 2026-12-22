## Problem

`docs/FUNCTION_REFERENCE.md` Phase 11 documents `AllomorphOperations` form and morph-type
helpers but omits **clone** and **orphan-cleanup** wrappers that shipped with issues **#646**
(`Duplicate` HVO-safe `insert_after`) and **#231** (`RemoveOrphaned` alternate-list hygiene).
Integrators duplicating alternates or repairing lexeme-form double-listing therefore have no
catalog entry for the factory dispatch, `deep=False` no-op contract, or
`RemoveOrphanedAlternatesResult` shape.

## Scope (this slice)

- Extend Phase 11 `AllomorphOperations` in `FUNCTION_REFERENCE.md` with:
  - `Duplicate(item_or_hvo, insert_after=True, deep=False)` (stem vs affix factory,
    #646 insert placement, lexeme-form source adds as alternate)
  - `RemoveOrphaned(entry=None, progress=None)` (#231 duplicate-lexeme and invalid-stale
    removals; note valid unreferenced alternates are kept)
- Offline ratchet test pinning required phrases.

## Out of scope

- Operations code changes, `MIGRATION_GUIDE` / `API_ISSUES` / `CHANGELOG`, live LCM.
- Sync trio, stem-name, inflection-class, required-features rows (open slices #1285–#1309).

Part of documentation hygiene for **#231** (orphan cleanup family) and **#646** (duplicate
insert_after HVO indexing).